from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from app.deps import get_db
from app.utils import qr_utils
from app.utils.geofence import inside_campus
from app.auth import create_token, verify_password, hash_password
import os

PHOTO_DIR = "static/photos"
os.makedirs(PHOTO_DIR, exist_ok=True)

router = APIRouter(prefix="/student", tags=["student"])

# ------------------- Photo Upload & QR ------------------- #
@router.post("/upload-photo/{student_id}")
def upload_photo(student_id: str, file: UploadFile = File(...), db=Depends(get_db)):
    student = db.students.find_one({"_id": student_id})
    if not student:
        raise HTTPException(404, "Student not found")
    if student.get("status") == "active":
        raise HTTPException(400, "Photo already uploaded")

    photo_path = os.path.join(PHOTO_DIR, f"{student_id}.png")
    with open(photo_path, "wb") as f:
        f.write(file.file.read())

    qr_path = qr_utils.generate_qr(student_id)

    db.students.update_one({"_id": student_id}, {"$set": {
        "status": "active",
        "photo_url": photo_path,
        "qr_code_url": qr_path
    }})

    return {"message": "Photo uploaded, QR generated", "qr_code": qr_path}

# ------------------- Get QR ------------------- #
@router.get("/qr/{student_id}")
def get_qr(student_id: str, db=Depends(get_db), lat: float = 0.0, lon: float = 0.0):
    if not inside_campus(lat, lon):
        raise HTTPException(403, "Outside campus")

    student = db.students.find_one({"_id": student_id})
    if not student or student["status"] != "active":
        raise HTTPException(404, "Student not active")

    return {"qr_code": student["qr_code_url"]}

# ------------------- Student Login ------------------- #
@router.post("/login")
def login_student(roll_no: str, password: str, db=Depends(get_db)):
    student = db.students.find_one({"roll_no": roll_no})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    if not verify_password(password, student["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token({"role": "student", "id": student["_id"], "roll_no": student["roll_no"]})
    return {"access_token": token, "token_type": "bearer"}

# ------------------- Change Password ------------------- #
@router.post("/change-password")
def change_password(roll_no: str, old_password: str, new_password: str, db=Depends(get_db)):
    student = db.students.find_one({"roll_no": roll_no})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    if not verify_password(old_password, student["password"]):
        raise HTTPException(status_code=401, detail="Old password incorrect")

    db.students.update_one(
        {"roll_no": roll_no},
        {"$set": {"password": hash_password(new_password)}}
    )
    return {"message": "Password changed successfully"}

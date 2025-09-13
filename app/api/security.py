from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime
from app.deps import get_db
from app.auth import create_token, verify_password, hash_password
from app.auth import verify_token

router = APIRouter(prefix="/security", tags=["security"])


# ------------------- Security Login ------------------- #
@router.post("/login")
def login_security(employee_id: str, password: str, db=Depends(get_db)):
    security = db.security.find_one({"_id": employee_id})
    if not security:
        raise HTTPException(status_code=404, detail="Security not found")
    if not verify_password(password, security["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token({"role": "security", "id": security["_id"], "name": security["name"]})
    return {"access_token": token, "token_type": "bearer"}


# ------------------- Change Password ------------------- #
@router.post("/change-password")
def change_password(employee_id: str, old_password: str, new_password: str, db=Depends(get_db)):
    security = db.security.find_one({"_id": employee_id})
    if not security:
        raise HTTPException(status_code=404, detail="Security not found")
    if not verify_password(old_password, security["password"]):
        raise HTTPException(status_code=401, detail="Old password incorrect")

    db.security.update_one(
        {"_id": employee_id},
        {"$set": {"password": hash_password(new_password)}}
    )
    return {"message": "Password changed successfully"}


# ------------------- Scan Student QR ------------------- #
@router.post("/scan-qr")
def scan_qr(student_id: str, db=Depends(get_db), user=Depends(verify_token("security"))):
    student = db.students.find_one({"_id": student_id})
    if not student or student.get("status") != "active":
        raise HTTPException(status_code=404, detail="Student not active or not found")

    # Log access
    log = {
        "student_id": student_id,
        "security_id": user["id"],
        "time": datetime.utcnow().isoformat()
    }
    db.access_logs.insert_one(log)

    return {"message": f"Access granted for student {student_id}"}

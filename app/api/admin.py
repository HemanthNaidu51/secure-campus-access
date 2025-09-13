from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
import csv
from io import StringIO
from app.auth import create_token, hash_password, verify_password, verify_token
from app.database import users_collection
from app.deps import get_db  

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.post("/register-students")
def register_students(file: UploadFile = File(...), payload=Depends(verify_token("admin"))):
    content = file.file.read().decode("utf-8")
    csv_reader = csv.DictReader(StringIO(content))

    created_users = []
    for row in csv_reader:
        username = row["student_id"]  # from CSV column
        dob = row["dob"]              # YYYY-MM-DD
        password = hash_password(dob)

        user = {
            "username": username,
            "password": password,
            "role": "student",
            "name": row["name"],
            "dob": row["dob"]
        }
        users_collection.insert_one(user)
        created_users.append({"username": username, "password": dob}) 

    return {"message": "Students registered successfully", "credentials": created_users}


@router.post("/register-security")
def register_security(file: UploadFile = File(...), payload=Depends(verify_token("admin"))):
    content = file.file.read().decode("utf-8")
    csv_reader = csv.DictReader(StringIO(content))

    created_users = []
    for row in csv_reader:
        username = row["emp_id"]       # from CSV column
        emp_name = row["name"]         # employee name
        password = hash_password(emp_name)

        user = {
            "username": username,
            "password": password,
            "role": "security",
            "name": emp_name
        }
        users_collection.insert_one(user)
        created_users.append({"username": username, "password": emp_name})  # return plain for admin

    return {"message": "Security staff registered successfully", "credentials": created_users}

@router.post("/login")
def admin_login(username: str, password: str, db=Depends(get_db)):
    admin = db.admins.find_one({"username": username})
    if not admin:
        raise HTTPException(404, "Admin not found")
    if not verify_password(password, admin["password"]):
        raise HTTPException(401, "Invalid credentials")

    token = create_token({"role": "admin", "username": username})
    return {"access_token": token, "token_type": "bearer"}


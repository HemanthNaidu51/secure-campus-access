# main.py
from fastapi import FastAPI, Depends
from app.api import admin, student, security
from app.deps import get_db

app = FastAPI(title="Campus Access Backend")

app.include_router(admin.router)
app.include_router(student.router)
app.include_router(security.router)

@app.get("/")
def root():
    return {"msg": "Campus Access API running"}


# ------------------- New Endpoint ------------------- #
@app.get("/all-data")
def get_all_data(db=Depends(get_db)):
    students = list(db.students.find())  # exclude _id if you want
    security_staff = list(db.security.find({}, {"_id": 0}))
    admins = list(db.admins.find({}, {"_id": 0}))
    users = list(db.users_collection.find({}, {"_id": 0, "password": 0}))  # hide passwords

    return {
        "students": students,
        "security": security_staff,
        "admins": admins,
        "users": users
    }



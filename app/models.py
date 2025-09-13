from pydantic import BaseModel, Field, EmailStr
from typing import Optional

# Student model
class Student(BaseModel):
    id: str = Field(..., alias="_id")
    name: str
    roll_no: str
    dob: str
    status: str = "pending_photo"   # student is added but not active until photo uploaded
    photo_url: Optional[str] = None
    qr_code_url: Optional[str] = None


# Admin model
class Admin(BaseModel):
    id: str = Field(..., alias="_id")
    username: str
    password: str   # store hashed password in DB


# Security model
class Security(BaseModel):
    id: str = Field(..., alias="_id")
    name: str
    email: EmailStr
    password: str   # store hashed password in DB


# Access logs (when a student enters/exits)
class AccessLog(BaseModel):
    id: str = Field(..., alias="_id")
    student_id: str
    time: str
    security_id: str
    status: str   



from fastapi import Form
from pydantic import BaseModel, EmailStr, field_validator

class CreateUser(BaseModel):
    name: str = Form()
    email: EmailStr = Form()
    password: str = Form()
    role: str = "user"     

    
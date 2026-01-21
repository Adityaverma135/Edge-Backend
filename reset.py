from pydantic import BaseModel

class Reset_password(BaseModel):
    email:str
    otp:str
    new_password: str
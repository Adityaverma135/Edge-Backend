from pydantic import BaseModel

class Otp(BaseModel):
    opt: str
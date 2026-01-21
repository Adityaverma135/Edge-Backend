from pydantic import BaseModel

class Billing(BaseModel):
    address: str
    payment_mode: str
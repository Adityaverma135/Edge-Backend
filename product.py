from pydantic import BaseModel

class ProductCreate(BaseModel):
    p_id: str
    p_name: str
    category: str
    descp: str
    price: int
    quantity: int
    
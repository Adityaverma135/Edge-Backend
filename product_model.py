from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import ARRAY
from cr_acc_model  import Base

class Products(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, unique=True, index=True, autoincrement=True)
    product_id = Column(String(255), unique=True)
    name = Column(String(255), nullable=False)
    category = Column(String(255), nullable=False)
    description = Column(String(500))
    price = Column(Integer, nullable=False)
    stock = Column(Boolean, default=True)
    quantity = Column(Integer, nullable=False)
    img_url = Column(ARRAY(String), nullable=False)

    items = relationship("Cart", back_populates="product", cascade="all, delete-orphan")
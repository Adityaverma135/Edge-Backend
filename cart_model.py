from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from cr_acc_model import Base 

class Cart(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    quantity = Column(Integer, nullable=False, default=1)

    user = relationship("CreateAccount", back_populates="items")
    product = relationship("Products", back_populates="items")


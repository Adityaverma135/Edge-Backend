from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from cr_acc_model import Base

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False) 
    gender = Column(String(255)) 
    email = Column(String(255), nullable=False)
    phone = Column(String,unique=True)
    address_1 = Column(String(500), nullable=True) 
    address_2 = Column(String(500), nullable=True)
    address_3 = Column(String(500), nullable=True)
    address_4 = Column(String(500), nullable=True)
    address_5 = Column(String(500), nullable=True)
    
    user = relationship(
        "CreateAccount",
        back_populates="profile"
    )


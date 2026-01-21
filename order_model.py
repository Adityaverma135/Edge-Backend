from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import ARRAY
from cr_acc_model  import Base

class Orders(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, unique=True, index=True, autoincrement=True)
    order_id = Column(String(30), unique=True, index=True)
    user_id = Column(String(255))
    name = Column(String(255), nullable=False)
    phone_no = Column(String(255), nullable=False)
    email = Column(String(500), nullable=False)
    address = Column(String, nullable=False)
    product_ids = Column(ARRAY(String), nullable=False)
    mode = Column(String(255), nullable= True)

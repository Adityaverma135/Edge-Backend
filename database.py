from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

db_url = "postgresql://postgres:Aadika%400112@localhost:5432/ProjectX"

engine = create_engine(db_url)

session = sessionmaker(autocommit = False, autoflush= False, bind= engine)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from config import DATA_URL
import os 

os.makedirs("data", exist_ok=True)
engine = create_engine(DATA_URL) #   type: ignore


SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    with SessionLocal() as session:
        yield session

    
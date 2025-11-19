# create_tables.py
from app.database import engine, Base

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("Tablas creadas.")

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from urllib.parse import quote_plus

password = quote_plus("Rj@nnat77111!")  # Replace with your actual password

# SQLALCHEMY_DATABASE_URL = "sqlite:///./todosApp.db"
# SQLALCHEMY_DATABASE_URL = f"postgresql+psycopg2://postgres:{password}@localhost:5432/todo_db"  # Update with your PostgreSQL connection details
SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://root:{password}@127.0.0.1:3306/todo_db"  # Update with your MySQL connection details
engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
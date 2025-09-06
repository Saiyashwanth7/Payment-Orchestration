from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import os
from dotenv import load_dotenv
load_dotenv()


SQL_DB_URL = os.getenv("DATABASE_URL")

engine = create_engine(SQL_DB_URL, connect_args={"check_same_thread": False})

sessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()

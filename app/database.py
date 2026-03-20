import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean 
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

load_dotenv()

user = os.getenv("POSTGRES_USER")
password = os.getenv("POSTGRES_PASSWORD")
db_name = os.getenv("POSTGRES_DB")
db_host = os.getenv("DB_HOST", "localhost") # "db" para docker, "localhost" para local
#db_host="localhost"
# La URL de conexión (usa los datos del docker-compose.yml)
SQLALCHEMY_DATABASE_URL = f"postgresql://{user}:{password}@{db_host}:5432/{db_name}"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Esta es la "maqueta" de tu tabla en Postgres
class Notificacion(Base):
    __tablename__ = "notificaciones"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String)
    mensaje = Column(String)
    estado = Column(String, default="Enviado")
    fecha_envio = Column(DateTime, default=datetime.datetime.utcnow)

class User(Base):
    __tablename__="users"

    id=Column(Integer,primary_key=True,index=True)
    username=Column(String,unique=True,index=True)
    email=Column(String,unique=True,index=True)
    hashed_password=Column(String)
    role=Column(String,default="user")
    is_active=Column(Boolean,default=True)

# Crea la tabla físicamente si no existe
Base.metadata.create_all(bind=engine)
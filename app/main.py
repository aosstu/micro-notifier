import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Security, Depends,status,APIRouter
from fastapi.security.api_key import APIKeyHeader
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import SessionLocal, User
from app.security import get_password_hash, verify_password, create_access_token
from starlette import status
from celery import Celery
from app.schemas import NotificacionRequest, NotificacionResponse
import app.schemas as schemasAPP
from app.database import Base, engine
# Cargamos el archivo .env
load_dotenv()

api_key_header=APIKeyHeader(name=os.getenv("API_KEY_NAME"),auto_error=False)

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

app = FastAPI(title="Micro-Engine Notifier",description=
"""
Backend especializado para el procesamiento asíncrono de alertas.
    
    * **Seguridad:** Requiere X-API-KEY en los headers.
    * **Rendimiento:** Utiliza Redis como broker y Celery como worker.
    * **Persistencia:** Todo queda registrado en PostgreSQLaa.
"""
)
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
#validacion
async def get_api_key(api_key_header:str = Depends(api_key_header)):
    if api_key_header == os.getenv("API_KEY"):
        return api_key_header
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="no tenis permisos para entrar a este back"
        )

# Configuramos Celery para que use el Redis que acabamos de levantar
celery_app = Celery(
    "worker",
    broker=os.getenv("REDIS_BACK"),
    backend=os.getenv("REDIS_BACK")
)

@app.get("/")
async def root():
    return {"message": "Sistema de notificaciones activo"}

@app.post("/enviar-alerta",response_model=NotificacionResponse,status_code=status.HTTP_202_ACCEPTED,dependencies=[Depends(get_api_key)],tags=["Notificaciones"],summary="Encolar una nueva notificacion asíncrona")
async def enviar_alerta(request:NotificacionRequest):
    # Aquí enviamos la tarea a la cola de Redis
    # .delay() hace que la tarea sea ASÍNCRONA
    task = celery_app.send_task("enviar_notificacion_task", args=[request.email, request.mensaje])
    return {"status": "Tarea encolada", "task_id": task.id}

@app.post("/auth/register", response_model=schemasAPP.UserOut, tags=["Auth"])
def register(user: schemasAPP.UserCreate, db: Session=Depends(get_db)):
    #ver si existe
    db_user=db.query(User).filter(User.username==user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="El usuario ya existe")
    
    # hasheo
    hashed_psw = get_password_hash(user.password)
    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_psw,
        role=user.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/auth/login",response_model=schemasAPP.Token,tags=["Auth"])
def login(form_data:OAuth2PasswordRequestForm=Depends(),db: Session=Depends(get_db)):
    #buscar usuario
    user=db.query(User).filter(User.username==form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Creedenciales malas"
        )
    
    #crear el token con el rol
    access_token=create_access_token(data={"sub":user.username,"role":user.role})
    return {"access_token":access_token,"token_type":"bearer"}
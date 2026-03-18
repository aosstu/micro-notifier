import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Security, Depends
from fastapi.security.api_key import APIKeyHeader
from starlette import status
from celery import Celery
from schemas import NotificacionRequest, NotificacionResponse

# Cargamos el archivo .env
load_dotenv()

api_key_header=APIKeyHeader(name=os.getenv("API_KEY_NAME"),auto_error=False)

app = FastAPI(title="Micro-Engine Notifier",description=
"""
Backend especializado para el procesamiento asíncrono de alertas.
    
    * **Seguridad:** Requiere X-API-KEY en los headers.
    * **Rendimiento:** Utiliza Redis como broker y Celery como worker.
    * **Persistencia:** Todo queda registrado en PostgreSQL.
"""
)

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

@app.post("/enviar-alerta",response_model=NotificacionResponse,status_code=status.HTTP_202_ACCEPTED,dependencies=[Depends(get_api_key)],tags=["Notificaciones"],summary=["Encolar una nueva notificacion asíncrona"])
async def enviar_alerta(request:NotificacionRequest):
    # Aquí enviamos la tarea a la cola de Redis
    # .delay() hace que la tarea sea ASÍNCRONA
    task = celery_app.send_task("enviar_notificacion_task", args=[request.email, request.mensaje])
    return {"status": "Tarea encolada", "task_id": task.id}
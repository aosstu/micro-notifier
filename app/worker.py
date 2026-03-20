import time
import os
from dotenv import load_dotenv
from celery import Celery
from app.database import SessionLocal, Notificacion

# Cargamos el archivo .env
load_dotenv()
# Conectamos el worker a la misma "bodega" (Redis) que la API
celery_app = Celery(
    "worker",
    broker=os.getenv("REDIS_BACK"),
    backend=os.getenv("REDIS_BACK")
)

@celery_app.task(name="enviar_notificacion_task")
def enviar_notificacion_task(email, mensaje):
    print(f" [Obrero] Iniciando envío para: {email}...")
    
    #simular enviio
    time.sleep(5)
    
    print(f" [Obrero] ¡Éxito! Mensaje '{mensaje}' enviado a {email}")
    
    #persistencia en la base de datos
    db=SessionLocal()
    try:
        nueva_notif=Notificacion(email=email,mensaje=mensaje)
        db.add(nueva_notif)
        db.commit()
        print(f"[DB] registro creado para {email}")
    except Exception as e:
        print(f"[ERROR] No se pudo guardar en DB: {e}")
        db.rollback()
    finally:
        db.close()
    return {"status": "Enviado y registrado en DB", "to": email}
from pydantic import BaseModel, Field, EmailStr
from typing import Optional

#para crear un usuario
class UserCreate(BaseModel):
    username:str
    email:EmailStr
    password:str
    role: Optional[str]="user"

#esto es la clase que se retorna al solicitar un usuario
class UserOut(BaseModel):
    id:int
    username:str
    email:EmailStr
    role:str
    is_active:bool

    class Config:
        from_attributes=True

#para loguearse
class Token(BaseModel):
    access_token:str
    token_type:str

class NotificacionRequest(BaseModel):
    # Usamos Field para agregar descripción y ejemplos al Swagger
    email: EmailStr = Field(
        ..., 
        description="Correo electrónico del destinatario",
        example="ariel.dev@ingenieria.cl"
    )
    mensaje: str = Field(
        ..., 
        min_length=5, 
        max_length=500,
        description="Contenido de la alerta o mensaje",
        example="Alerta: El servidor de base de datos superó el 90% de uso."
    )

class NotificacionResponse(BaseModel):
    status: str = Field(..., example="Tarea encolada")
    task_id: str = Field(..., example="550e8400-e29b-41d4-a716-446655440000")
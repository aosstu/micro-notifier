from pydantic import BaseModel, Field, EmailStr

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
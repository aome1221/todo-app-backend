from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# --- ИСПРАВЛЕННЫЙ CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"], # Разрешаем оба варианта localhost
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],      # Явно перечисляем все методы
    allow_headers=["*"],
)

# --- СХЕМЫ ЗАДАЧ ---
class TaskSchema(BaseModel):
    id: str
    title: str
    completed: bool

class TaskCreateSchema(BaseModel):
    title: str

tasks: list[TaskSchema] = []

# --- СХЕМА И ПЕРЕМЕННАЯ ДЛЯ КНИГИ ---
class BookSchema(BaseModel):
    book: str

book = "Еще не выбрана"

# --- СТАРЫЕ ЭНДПОИНТЫ ЗАДАЧ ---
@app.get("/tasks")
def get_tasks() -> list[TaskSchema]:
    return tasks

@app.post("/tasks")
def create_task(payload: TaskCreateSchema) -> TaskSchema:
    new_task = TaskSchema(id=str(uuid4()), title=payload.title, completed=False)
    tasks.append(new_task)
    return new_task

# --- СТАРЫЕ ЭНДПОИНТЫ КНИГИ ---
@app.post("/book")
def set_book(payload: BookSchema):
    global book  
    book = payload.book
    return {"message": "Книга сохранена", "current_book": book}

@app.get("/book")
def get_book():
    return f"Любимая книга: {book}"

# ==========================================
# НОВЫЙ КОД ДЛЯ PATCH И DELETE
# ==========================================

# --- НОВЫЕ СХЕМЫ ДЛЯ ОБНОВЛЕНИЯ ---
class TaskUpdateTitleSchema(BaseModel):
    title: str

class TaskUpdateCompletedSchema(BaseModel):
    completed: bool

# --- PATCH ЭНДПОИНТ (Изменение задачи) ---
@app.patch("/tasks/{task_id}")
def update_task(task_id: str, payload: TaskUpdateTitleSchema | TaskUpdateCompletedSchema):
    for task in tasks:
        if task.id == task_id:
            if isinstance(payload, TaskUpdateTitleSchema):
                task.title = payload.title
            elif isinstance(payload, TaskUpdateCompletedSchema):
                task.completed = payload.completed
            return task
    raise HTTPException(status_code=404, detail="Task not found")

# --- DELETE ЭНДПОИНТ (Удаление задачи) ---
@app.delete("/tasks/{task_id}")
def delete_task(task_id: str):
    for i, task in enumerate(tasks):
        if task.id == task_id:
            tasks.pop(i)
            return {"message": "Задача успешно удалена"}
    raise HTTPException(status_code=404, detail="Task not found")
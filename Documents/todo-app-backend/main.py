from uuid import uuid4
from fastapi import FastAPI, status, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

# --- НАСТРОЙКА CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# ==========================================
# 1. ЗАДАЧИ (Полный CRUD)
# ==========================================
class TaskSchema(BaseModel):
    id: str
    title: str
    completed: bool

class TaskCreateSchema(BaseModel):
    title: str

class TaskUpdateSchema(BaseModel):
    title: str | None = None
    completed: bool | None = None

tasks: list[TaskSchema] = []

@app.get("/tasks")
def get_tasks() -> list[TaskSchema]:
    return tasks

@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreateSchema) -> TaskSchema:
    new_task = TaskSchema(id=str(uuid4()), title=payload.title, completed=False)
    tasks.append(new_task)
    return new_task

@app.patch("/tasks/{task_id}")
def update_task(task_id: str, payload: TaskUpdateSchema):
    for task in tasks:
        if task.id == task_id:
            if payload.title is not None:
                task.title = payload.title
            if payload.completed is not None:
                task.completed = payload.completed
            return task
    raise HTTPException(status_code=404, detail="Task not found")

@app.delete("/tasks/{task_id}")
def delete_task(task_id: str):
    for i, task in enumerate(tasks):
        if task.id == task_id:
            tasks.pop(i)
            return {"message": "Задача успешно удалена"}
    raise HTTPException(status_code=404, detail="Task not found")

# ==========================================
# 2. КНИГА (Ваш старый код)
# ==========================================
class BookSchema(BaseModel):
    book: str

book = "Еще не выбрана"

@app.post("/book")
def set_book(payload: BookSchema):
    global book  
    book = payload.book
    return {"message": "Книга сохранена", "current_book": book}

@app.get("/book")
def get_book():
    return f"Любимая книга: {book}"

# ==========================================
# 3. КАТЕГОРИИ (Новое задание)
# ==========================================

# Схемы
class CategorySchema(BaseModel):
    id: str
    name: str

class CategoryCreate(BaseModel):
    name: str

class CategoryUpdate(BaseModel):
    name: str

# Глобальный список
categories: list[CategorySchema] = []

# Эндпоинты
@app.get("/categories", response_model=list[CategorySchema])
def get_categories():
    return categories

@app.post("/categories", response_model=CategorySchema, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate):
    new_category = CategorySchema(id=str(uuid4()), name=payload.name)
    categories.append(new_category)
    return new_category

@app.patch("/categories/{category_id}", response_model=CategorySchema)
def update_category(category_id: str, payload: CategoryUpdate):
    for category in categories:
        if category.id == category_id:
            category.name = payload.name
            return category
    raise HTTPException(status_code=404, detail="Category not found")

@app.delete("/categories/{category_id}")
def delete_category(category_id: str):
    for i, category in enumerate(categories):
        if category.id == category_id:
            categories.pop(i)
            return {"message": "Категория успешно удалена"}
    raise HTTPException(status_code=404, detail="Category not found")
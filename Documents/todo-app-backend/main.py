from contextlib import asynccontextmanager
from uuid import uuid4
from fastapi import FastAPI, status, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, String, Boolean, select
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Mapped, mapped_column, Session

# --- НАСТРОЙКА БАЗЫ ДАННЫХ ---
DATABASE_URL = "postgresql+psycopg://postgres:admin@127.0.0.1:15432/postgres"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    """Базовый класс для всех моделей таблиц БД"""
    id: Mapped[str] = mapped_column(primary_key=True, default=lambda: str(uuid4()))

class TaskORM(Base):
    """Модель для таблицы задачи в Базе Данных"""
    __tablename__ = "tasks"
    title: Mapped[str] = mapped_column(String)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)

class CategoryORM(Base):
    """Модель для таблицы категории в Базе Данных"""
    __tablename__ = "categories"
    name: Mapped[str] = mapped_column(String)

class BookORM(Base):
    """Модель для таблицы книги в Базе Данных"""
    __tablename__ = "book"
    # id уже есть в Base
    book: Mapped[str] = mapped_column(String, default="Еще не выбрана")

# --- ЖИЗНЕННЫЙ ЦИКЛ (Создание таблиц при старте) ---
@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# --- ЗАВИСИМОСТЬ ДЛЯ ПОЛУЧЕНИЯ СЕССИИ БД ---
def get_db():
    """Функция для создания сессий с БД"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==========================================
# 1. ЗАДАЧИ (Полный CRUD с БД)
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

def task_to_model(task: TaskORM) -> TaskSchema:
    """Конвертация объекта ORM в Pydantic"""
    return TaskSchema(id=task.id, title=task.title, completed=task.completed)

@app.get("/tasks", response_model=list[TaskSchema])
def get_tasks(db: Session = Depends(get_db)):
    """Получить список задач"""
    tasks = db.scalars(select(TaskORM)).all()
    return [task_to_model(task) for task in tasks]

@app.post("/tasks", response_model=TaskSchema, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreateSchema, db: Session = Depends(get_db)):
    """Создать новую задачу"""
    new_task = TaskORM(title=payload.title, completed=False)
    db.add(new_task)
    db.commit()
    db.refresh(new_task) # Обновляем объект, чтобы получить сгенерированный id
    return task_to_model(new_task)

@app.patch("/tasks/{task_id}", response_model=TaskSchema)
def update_task(task_id: str, payload: TaskUpdateSchema, db: Session = Depends(get_db)):
    """Обновить существующую задачу"""
    task = db.get(TaskORM, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена")

    if payload.title is not None:
        task.title = payload.title
    if payload.completed is not None:
        task.completed = payload.completed
    
    db.commit()
    db.refresh(task)
    return task_to_model(task)

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str, db: Session = Depends(get_db)) -> None:
    """Удалить задачу"""
    task = db.get(TaskORM, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена")

    db.delete(task)
    db.commit()
    # При 204 No Content тело ответа не возвращается

# ==========================================
# 2. КНИГА (Сохранение в БД)
# ==========================================
class BookSchema(BaseModel):
    book: str

@app.post("/book")
def set_book(payload: BookSchema, db: Session = Depends(get_db)):
    book_record = db.query(BookORM).first()
    if not book_record:
        book_record = BookORM(book=payload.book)
        db.add(book_record)
    else:
        book_record.book = payload.book
    
    db.commit()
    db.refresh(book_record)
    return {"message": "Книга сохранена", "current_book": book_record.book}

@app.get("/book")
def get_book(db: Session = Depends(get_db)):
    book_record = db.query(BookORM).first()
    if not book_record:
        return "Любимая книга: Еще не выбрана"
    return f"Любимая книга: {book_record.book}"

# ==========================================
# 3. КАТЕГОРИИ (Полный CRUD с БД)
# ==========================================
class CategorySchema(BaseModel):
    id: str
    name: str

class CategoryCreate(BaseModel):
    name: str

class CategoryUpdate(BaseModel):
    name: str

@app.get("/categories", response_model=list[CategorySchema])
def get_categories(db: Session = Depends(get_db)):
    return db.query(CategoryORM).all()

@app.post("/categories", response_model=CategorySchema, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
    new_category = CategoryORM(name=payload.name)
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category

@app.patch("/categories/{category_id}", response_model=CategorySchema)
def update_category(category_id: str, payload: CategoryUpdate, db: Session = Depends(get_db)):
    category = db.query(CategoryORM).filter(CategoryORM.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    category.name = payload.name
    db.commit()
    db.refresh(category)
    return category

@app.delete("/categories/{category_id}")
def delete_category(category_id: str, db: Session = Depends(get_db)):
    category = db.query(CategoryORM).filter(CategoryORM.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    db.delete(category)
    db.commit()
    return {"message": "Категория успешно удалена"}
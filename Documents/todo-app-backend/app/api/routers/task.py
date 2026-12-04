from fastapi import APIRouter



router = APIRouter(prefix="/tasks")


@router.get("", response_model=list[TaskSchema])
def get_tasks() -> list [TaskSchema]:
    

@router.post("", response_model=TaskSchema, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreateSchema):
   

@router.patch("{task_id}", response_model=TaskSchema)
def update_task(task_id: str, payload: TaskUpdateSchema, ) -> TaskSchema:
    

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str) -> None:
   

class BookSchema(BaseModel):
    book: str

@router.post("/book")
def set_book(payload: BookSchema):
    

@router.get("/book")
def get_book():
    
    
 

@router.get("/categories", response_model=list[CategorySchema])
def get_categories():
    

@router.post("/categories", response_model=CategorySchema, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate):
    

@router.patch("/categories/{category_id}", response_model=CategorySchema)
def update_category(category_id: str, payload: CategoryUpdate):
    

@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: str):
    
from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
import asyncio

import models
from database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)

app = FastAPI()
connected_clients: List[WebSocket] = []

# ------------------- CORS -------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # can restrict later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------- Schemas -------------------
class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

class TodoOut(TodoCreate):
    id: int

    class Config:
        from_attributes = True  # ✅ replaces orm_mode = True (Pydantic v2)

# ------------------- Dependency -------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ------------------- WebSockets -------------------
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            await websocket.receive_text()  # Wait for messages (not required)
    except WebSocketDisconnect:
        connected_clients.remove(websocket)
        print("Client disconnected")

async def broadcast_todo_update(todo):
    """Send a new todo to all connected clients"""
    for client in connected_clients:
        try:
            await client.send_json(todo)
        except Exception:
            connected_clients.remove(client)

# ------------------- Routes -------------------

# ✅ Get all todos
@app.get("/todos", response_model=List[TodoOut])
def get_todos(db: Session = Depends(get_db)):
    return db.query(models.Todo).all()

# ✅ Create a new todo
@app.post("/todos", response_model=TodoOut)
async def create_todo(todo: TodoCreate, db: Session = Depends(get_db)):
    db_todo = models.Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)

    # Notify all connected WebSocket clients
    asyncio.create_task(
    broadcast_todo_update(TodoOut.model_validate(db_todo, from_attributes=True).dict())
        )

    return db_todo

# ✅ Search todos by title
@app.get("/todos/search/{title_fragment}", response_model=List[TodoOut])
def read_todos_by_title(title_fragment: str, db: Session = Depends(get_db)):
    return db.query(models.Todo).filter(models.Todo.title.ilike(f"%{title_fragment}%")).all()

# ✅ Update todo by title
@app.put("/todos/{title}", response_model=TodoOut)
def update_todo(title: str, todo: TodoCreate, db: Session = Depends(get_db)):
    db_todo = db.query(models.Todo).filter(models.Todo.title == title).first()
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    db_todo.title = todo.title
    db_todo.description = todo.description
    db_todo.completed = todo.completed
    db.commit()
    db.refresh(db_todo)
    return db_todo

# ✅ Delete todo by title
@app.delete("/todos/{title}", response_model=TodoOut)
def delete_todo(title: str, db: Session = Depends(get_db)):
    db_todo = db.query(models.Todo).filter(models.Todo.title == title).first()
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(db_todo)
    db.commit()
    return db_todo

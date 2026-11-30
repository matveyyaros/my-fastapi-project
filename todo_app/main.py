import sqlite3
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from contextlib import contextmanager

app = FastAPI(title="ToDo Service", description="CRUD operations for todo items")

DATABASE = "/app/data/todo.db"


class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TodoItem(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool


def init_db():
    import os
    os.makedirs("/app/data", exist_ok=True)
    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN DEFAULT 0
            )
        """)
        conn.commit()


@contextmanager
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


@app.on_event("startup")
def startup():
    init_db()


@app.post("/items", response_model=TodoItem, status_code=201)
def create_item(item: TodoCreate):
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, int(item.completed))
        )
        conn.commit()
        item_id = cursor.lastrowid
        return TodoItem(
            id=item_id,
            title=item.title,
            description=item.description,
            completed=item.completed
        )


@app.get("/items", response_model=list[TodoItem])
def get_items():
    with get_db() as conn:
        rows = conn.execute("SELECT id, title, description, completed FROM todos").fetchall()
        return [
            TodoItem(
                id=row["id"],
                title=row["title"],
                description=row["description"],
                completed=bool(row["completed"])
            )
            for row in rows
        ]


@app.get("/items/{item_id}", response_model=TodoItem)
def get_item(item_id: int):
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, title, description, completed FROM todos WHERE id = ?",
            (item_id,)
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Item not found")
        return TodoItem(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            completed=bool(row["completed"])
        )


@app.put("/items/{item_id}", response_model=TodoItem)
def update_item(item_id: int, item: TodoUpdate):
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id, title, description, completed FROM todos WHERE id = ?",
            (item_id,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Item not found")

        new_title = item.title if item.title is not None else existing["title"]
        new_description = item.description if item.description is not None else existing["description"]
        new_completed = item.completed if item.completed is not None else bool(existing["completed"])

        conn.execute(
            "UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?",
            (new_title, new_description, int(new_completed), item_id)
        )
        conn.commit()

        return TodoItem(
            id=item_id,
            title=new_title,
            description=new_description,
            completed=new_completed
        )


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM todos WHERE id = ?", (item_id,))
        conn.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Item not found")
        return None

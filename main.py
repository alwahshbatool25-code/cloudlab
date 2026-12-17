

import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="CloudLab API",
    description="My first Python API",
    version="1.0.0"
)

DATABASE = "cloudlab.db"


class User(BaseModel):
    name: str
    age: int


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@app.on_event("startup")
def startup():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL
            )
        """)


@app.get("/")
def home():
    return {
        "message": "Hello, CloudLab!",
        "status": "running"
    }


@app.get("/about")
def about():
    return {
        "project": "CloudLab",
        "technology": "FastAPI + SQLite",
        "purpose": "Learning Cloud Computing"
    }


@app.post("/users")
def create_user(user: User):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO users (name, age) VALUES (?, ?)",
            (user.name, user.age)
        )
        new_id = cursor.lastrowid

        return {
            "message": "User created successfully",
            "user": {
                "id": new_id,
                "name": user.name,
                "age": user.age
            }
        }


@app.get("/users")
def get_users():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM users"
        ).fetchall()

        return [dict(row) for row in rows]


@app.get("/users/{user_id}")
def get_user(user_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

# Update a user
@app.put("/users/{user_id}")
def update_user(user_id: int, user: User):
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE users SET name = ?, age = ? WHERE id = ?",
            (user.name, user.age, user_id)
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return {
            "message": "User updated successfully",
            "user": {
                "id": user_id,
                "name": user.name,
                "age": user.age
            }
        }


# Delete a user
@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM users WHERE id = ?",
            (user_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return {
            "message": "User deleted successfully",
            "user_id": user_id
        }

        return dict(row)

import os
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Response
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field, constr, root_validator


router = APIRouter(prefix="/books", tags=["books"])


class Book(BaseModel):
    title: constr(strip_whitespace=True, min_length=1)
    author: constr(strip_whitespace=True, min_length=1)
    status: Literal["want to read", "reading", "finished"]
    date_started: Optional[date] = None
    date_finished: Optional[date] = None
    review: Optional[str] = None
    rating: Optional[int] = Field(default=None, ge=1, le=10, strict=True)
    notes: Optional[str] = None

    @root_validator(skip_on_failure=True)
    def check_dates(cls, values):
        started = values.get("date_started")
        finished = values.get("date_finished")
        if started and finished and finished < started:
            raise ValueError("Date finished cannot be before date started")
        return values


@contextmanager
def database():
    path = os.environ.get("BOOKS_DB_PATH", str(Path(__file__).parent / "books.sqlite"))
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    status TEXT NOT NULL,
                    date_started TEXT,
                    date_finished TEXT,
                    review TEXT,
                    rating INTEGER,
                    notes TEXT
                )"""
            )
            yield connection
    finally:
        connection.close()


@router.get("")
def list_books():
    with database() as connection:
        return [dict(row) for row in connection.execute("SELECT * FROM books ORDER BY id DESC")]


@router.post("", status_code=201)
def create_book(book: Book):
    values = jsonable_encoder(book)
    with database() as connection:
        cursor = connection.execute(
            """INSERT INTO books (title, author, status, date_started, date_finished, review, rating, notes)
               VALUES (:title, :author, :status, :date_started, :date_finished, :review, :rating, :notes)""",
            values,
        )
        return {"id": cursor.lastrowid, **values}


@router.put("/{book_id}")
def update_book(book_id: int, book: Book):
    values = jsonable_encoder(book)
    with database() as connection:
        cursor = connection.execute(
            """UPDATE books SET title=:title, author=:author, status=:status,
               date_started=:date_started, date_finished=:date_finished, review=:review,
               rating=:rating, notes=:notes WHERE id=:id""",
            {**values, "id": book_id},
        )
        if not cursor.rowcount:
            raise HTTPException(status_code=404, detail="Book not found")
        return {"id": book_id, **values}


@router.delete("/{book_id}", status_code=204)
def delete_book(book_id: int):
    with database() as connection:
        cursor = connection.execute("DELETE FROM books WHERE id=?", (book_id,))
        if not cursor.rowcount:
            raise HTTPException(status_code=404, detail="Book not found")
    return Response(status_code=204)

import pytest
from fastapi.testclient import TestClient

from src.app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("BOOKS_DB_PATH", str(tmp_path / "books.sqlite"))
    return TestClient(app)


def test_book_lifecycle_and_persistence(client):
    book = {
        "title": " A Book ",
        "author": "An Author",
        "status": "want to read",
        "notes": "Recommended by a friend",
    }
    response = client.post("/books", json=book)
    assert response.status_code == 201
    saved = response.json()
    assert saved["title"] == "A Book"
    assert client.get("/books").json() == [saved]

    saved.update(
        status="finished",
        date_started="2025-01-01",
        date_finished="2025-01-10",
        rating=9,
        review="Enjoyed it",
    )
    book_id = saved.pop("id")
    assert client.put(f"/books/{book_id}", json=saved).json() == {"id": book_id, **saved}
    assert client.get("/books").json() == [{"id": book_id, **saved}]
    assert client.delete(f"/books/{book_id}").status_code == 204
    assert client.get("/books").json() == []
    assert client.delete(f"/books/{book_id}").status_code == 404
    assert client.put(f"/books/{book_id}", json=saved).status_code == 404


@pytest.mark.parametrize(
    "changes",
    [
        {"title": "  "},
        {"author": ""},
        {"status": "unknown"},
        {"rating": 0},
        {"rating": 11},
        {"rating": 5.5},
        {"date_started": "2025-02-01", "date_finished": "2025-01-01"},
        {"date_started": "not a date"},
    ],
)
def test_invalid_books_are_rejected(client, changes):
    book = {"title": "Title", "author": "Author", "status": "reading", **changes}
    assert client.post("/books", json=book).status_code == 422
    assert client.get("/books").json() == []


def test_existing_activities_api_still_works(client):
    assert "Chess Club" in client.get("/activities").json()

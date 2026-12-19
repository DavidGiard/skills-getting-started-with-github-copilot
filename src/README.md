# My Reading List

Track books you want to read, are reading, or have finished. Add or edit a
book's title, author, dates, rating from 1 to 10, review, and notes, or delete
it from the list. Books are saved in `src/books.sqlite` and survive server
restarts. Set `BOOKS_DB_PATH` to use a different SQLite file.

From the repository root, install the dependencies and start the app:

```
pip install -r requirements.txt
uvicorn src.app:app --reload
```

Open http://localhost:8000 for the reading list or http://localhost:8000/docs
for API documentation. The `/books` API supports listing and creating books;
`/books/{id}` supports updating and deleting them.

## Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.
The original activities page is available at http://localhost:8000/static/index.html.

## Features

- View all available extracurricular activities
- Sign up for activities

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Run the application:

   ```
   uvicorn src.app:app --reload
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up for an activity                                             |

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

All data is stored in memory, which means data will be reset when the server restarts.

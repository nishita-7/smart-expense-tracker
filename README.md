# Smart Expense Tracker API

A small REST API for tracking personal expenses, built with **FastAPI** and **Pydantic**. Data is persisted to a local JSON file (`data/expenses.json`), created automatically on first run — no database required.


## Features

- `POST /expenses` — add an expense (`title`, `amount`, `category`, `date`)
- `GET /expenses` — list all expenses
- `GET /expenses?category=Food` — filter by category (case-insensitive; rejects unrecognized categories)
- `GET /expenses/total` — overall total + a breakdown by category
- `GET /expenses/{id}` — fetch a single expense
- `DELETE /expenses/{id}` — delete an expense
- Interactive API docs auto-generated at `/docs` (Swagger UI) and `/redoc`

Categories are constrained to a fixed set (`Food`, `Transport`, `Utilities`, `Entertainment`, `Health`, `Shopping`, `Other`) via a Python enum, to prevent near-duplicate categories like `"Food"` vs `"food"` vs `"Groceries"` from fragmenting the data.


## Requirements

- Python 3.10+


## Install

​```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
​```

On macOS/Linux, activate with `source venv/bin/activate` instead.


## Run the server

​```bash
uvicorn src.main:app --reload
​```

Run this from the project root (the folder containing `src/`, not from inside `src/` itself). The API will be available at `http://127.0.0.1:8000`, with Swagger docs at `http://127.0.0.1:8000/docs`.


## Run the tests

​```bash
pytest tests/ -v
​```

18 tests covering the happy paths, validation errors (negative amount, blank title, invalid category), edge cases (empty state, 404s, id stability after delete), and the category filter's case-insensitivity. Each test runs against a fresh, isolated temporary data file, so running tests never touches your real `data/expenses.json`.


## Example usage

```bash
# Add an expense
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"title":"Groceries","amount":45.50,"category":"Food","date":"2026-07-01"}'

# List all expenses
curl http://127.0.0.1:8000/expenses

# Filter by category (case-insensitive)
curl "http://127.0.0.1:8000/expenses?category=food"

# Totals (overall + by category)
curl http://127.0.0.1:8000/expenses/total

# Delete an expense
curl -X DELETE http://127.0.0.1:8000/expenses/1
```


## Run with Docker

Build the image:

​```bash
docker build -t expense-tracker .
​```

Run the container:

​```bash
docker run -p 8000:8000 expense-tracker
​```

The API will be available at `http://127.0.0.1:8000` & Swagger docs at `http://127.0.0.1:8000/docs`.

To persist expense data across container restarts, mount the `data/` folder as a volume:

​```bash
docker run -p 8000:8000 -v ${PWD}/data:/app/data expense-tracker
​```


## Project structure

expense-tracker/
- README.md
- AI_NOTES.md
- requirements.txt
- src/
  - main.py — FastAPI app and routes
  - models.py — Pydantic models, including the Category enum
  - storage.py — JSON-file-backed storage layer
- tests/
  - test_api.py — 18 pytest tests
- data/ — created automatically at runtime, gitignored


## Design notes

- Storage: a small `ExpenseStore` class wraps read/write access to a JSON file behind a thread lock, so it's easy to swap for a real database later without touching the route handlers.
- Category is a closed enum, not free text, chosen deliberately over a plain string to prevent data fragmentation. This does mean creating an expense with an invalid category (or wrong casing) is rejected with a 422.
- The category filter is intentionally more forgiving than category creation. `POST /expenses` requires exact casing (`Food`, not `food`), since that's normally machine-generated input. `GET /expenses?category=...` normalizes casing before matching, since a human is more likely to type a filter by hand — while still rejecting genuinely invalid categories (e.g. `?category=Banana` still returns a 422, not a silent empty list).
- IDs auto-increment and are not reused after deletion.


## Bonus

Docker support — see "Run with Docker" above. Verified by building and running the image locally, confirming all endpoints respond correctly through the mapped port.
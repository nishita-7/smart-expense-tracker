# Necessary Imports
import json
from datetime import date
from pathlib import Path 
from threading import Lock
from typing import Optional
from .models import Expense, ExpenseCreate

# Path to the JSON file (expense-tracker/data/expenses.json)
DEFAULT_DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "expenses.json"

# Constructor for the ExpenseStorage class
class ExpenseStore:
    def __init__(self, data_file: Path = DEFAULT_DATA_FILE):
        self._data_file = data_file
        self._lock = Lock()  # Thread-safe access to the data file
        self._data_file.parent.mkdir(parents=True, exist_ok=True)  # Ensure the directory exists
        if not self._data_file.exists():
            self._write([]) # Initialize the file with an empty list if it doesn't exist
    
    def _read(self) -> list[dict]:
        """Read the expenses from the JSON file"""
        with self._data_file.open("r", encoding="utf-8") as f:
            return json.load(f)
    
    def _write(self, rows: list[dict]) -> None:
        """Write the expenses to the JSON file"""
        with self._data_file.open("w", encoding="utf-8") as f:
            json.dump(rows, f, indent=2, default=str) 
    
    def _next_id(self, rows: list[dict]) -> int:
        """Generate the next unique ID for a new expense"""
        return max((row["id"] for row in rows), default=0) + 1

    def list_all(self) -> list[Expense]:
        """Return all expenses as a list of Expense objects"""
        return [Expense(**row) for row in self._read()]
    
    def list_by_category(self, category: str) -> list[Expense]:
        """Return expenses filtered by category"""
        return [
            e for e in self.list_all() if e.category.lower() == category.lower()
        ]
    
    def add(self, payload: ExpenseCreate) -> Expense:
        """Add a new expense and return the created Expense object"""
        with self._lock:
            rows = self._read()
            new_row = payload.model_dump()
            new_row["id"] = self._next_id(rows)
            new_row["date"] = new_row["date"].isoformat()  # Convert date to string for JSON serialization
            rows.append(new_row)
            self._write(rows)
            return Expense(**new_row)
    
    def delete(self, expense_id: int) -> bool:
        """Delete an expense by ID. Returns True if deleted, False if not found"""
        with self._lock:
            rows = self._read()
            remaining = [row for row in rows if row["id"] != expense_id]
            if len(remaining) == len(rows):
                return False  # No expense found with the given ID
            self._write(remaining)
            return True
    
    def get(self, expense_id: int) -> Optional[Expense]:
        """Retrieve a single expense by ID. Returns None if not found"""
        for e in self.list_all():
            if e.id == expense_id:
                return e
        return None
    
    def clear(self) -> None: 
        """Clear all expenses from the storage"""
        with self._lock:
            self._write([])  # Write an empty list to the file
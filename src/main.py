# Necessary Imports
from collections import defaultdict
from fastapi import FastAPI, HTTPException, Query, status

from .models import Expense, ExpenseCreate, CategoryTotal, TotalsResponse, Category
from .storage import ExpenseStore

# App setup
app = FastAPI(
    title="Smart Expense Tracker API",
    description="A simple REST API for tracking personal expenses, built with FastAPI and Pydantic.",
    version="1.0.0",
)

store = ExpenseStore()  # Initialize the expense storage

# The root route 
@app.get("/", tags=["meta"])
def root():
    return {"message": "Smart Expense Tracker API - see /docs for the API reference"}

# Health check
@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}

# Adding an expense
@app.post("/expenses", response_model=Expense, status_code=status.HTTP_201_CREATED, tags=["expenses"])
def add_expense(payload: ExpenseCreate):
    """Add a new expense"""
    return store.add(payload)

# Listing and filtering expenses
@app.get("/expenses", response_model=list[Expense], tags=["expenses"])
def list_expenses(category: str | None = Query(None, description="Filter by category (case-insensitive)")):
    """View all expenses, optionally filtered by category"""
    if category is None:
        return store.list_all()
    
    try:
        normalized = Category(category.title())
    except ValueError:
        valid = ", ".join(c.value for c in Category)
        raise HTTPException(status_code=422, detail=f"Invalid category '{category}'. Must be one of: {valid}")
    
    return store.list_by_category(normalized)

# Totaling expenses
@app.get("/expenses/total", response_model=TotalsResponse, tags=["expenses"])
def get_totals():
    """Overall total plus a breakdown of totals by category"""
    expenses = store.list_all()
    overall = round(sum(e.amount for e in expenses), 2)
    
    by_category: dict[str, float] = defaultdict(float)
    for e in expenses:
        by_category[e.category] += e.amount
    
    breakdown = [
        CategoryTotal(category=cat, total=round(total, 2)) 
        for cat, total in sorted(by_category.items())
    ]
    return TotalsResponse(overall_total=overall, by_category=breakdown)

# Single expense
@app.get("/expenses/{expense_id}", response_model=Expense, tags=["expenses"])
def get_expense(expense_id: int):
    """Fetch a single expense by id"""
    expense = store.get(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return expense

# Delete expense
@app.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["expenses"])
def delete_expense(expense_id: int):
    """Delete an expense by id"""
    deleted = store.delete(expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return None
# Import necessary modules
from datetime import date as date_type
from pydantic import BaseModel, Field, field_validator
from enum import Enum

# Predefined categories to ensure data integrity and consistency 
class Category(str, Enum):
    FOOD = "Food"
    TRANSPORT = "Transport"
    ENTERTAINMENT = "Entertainment"
    UTILITIES = "Utilities"
    HEALTH = "Health"
    SHOPPING = "Shopping"
    OTHER = "Other"

# Input shape for creating a new expense (What you enter)
# id is assigned by the server
class ExpenseCreate(BaseModel):
    title: str = Field(..., description="Short name for the expense", min_length=1, max_length=200)
    amount: float = Field(..., description="Must be a positive number", gt=0)
    category: Category = Field(..., description="Expense category, e.g. Food, Transport")
    date: date_type = Field(..., description="Date the expense occured, in YYYY-MM-DD format")

    # Custom check to ensure that title is not a blank string
    @field_validator("title")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be blank")
        return value.strip()

# Output shape for returning an expense (what the API returns to you)
class Expense(ExpenseCreate):
    id: int = Field(..., description="Unique identifier for the expense")

# Totals shapes
class CategoryTotal(BaseModel):
    category: Category = Field(..., description="Expense category")
    total: float = Field(..., description="Total amount spent in this category")

class TotalsResponse(BaseModel):
    overall_total: float = Field(..., description="Total amount spent across all categories")
    by_category: list[CategoryTotal] = Field(..., description="List of total amounts spent per category")
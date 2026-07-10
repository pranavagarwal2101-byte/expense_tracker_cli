"""
models.py
---------
A simple dataclass-based model for an Expense, plus validation logic.
Demonstrates dataclasses, type hints, and custom exceptions.
"""

from dataclasses import dataclass
from datetime import datetime

VALID_CATEGORIES = {
    "food", "transport", "rent", "utilities", "entertainment",
    "education", "health", "shopping", "other",
}


class ValidationError(Exception):
    """Raised when expense input data is invalid."""
    pass


@dataclass
class Expense:
    date: str
    category: str
    amount: float
    description: str = ""
    payment_method: str = "cash"
    id: int | None = None

    def __post_init__(self):
        self.validate()

    def validate(self):
        # Validate date format (YYYY-MM-DD)
        try:
            datetime.strptime(self.date, "%Y-%m-%d")
        except ValueError:
            raise ValidationError(f"Invalid date '{self.date}'. Use YYYY-MM-DD format.")

        # Validate category
        if self.category.lower() not in VALID_CATEGORIES:
            raise ValidationError(
                f"Invalid category '{self.category}'. Choose from: {', '.join(sorted(VALID_CATEGORIES))}"
            )
        self.category = self.category.lower()

        # Validate amount
        if self.amount <= 0:
            raise ValidationError("Amount must be a positive number.")

        self.amount = round(float(self.amount), 2)

    def to_dict(self):
        return {
            "date": self.date,
            "category": self.category,
            "amount": self.amount,
            "description": self.description,
            "payment_method": self.payment_method,
        }

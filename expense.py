from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class Expense:
    description: str
    amount: Decimal
    category: str
    date: date
    id: int | None = None

    def __post_init__(self):
        self.description = self.description.strip()
        self.category = self.category.strip()
        self.amount = Decimal(str(self.amount))

        if not self.description:
            raise ValueError("Description cannot be empty")

        if not self.amount.is_finite() or self.amount <= 0:
            raise ValueError("Amount must be a positive finite number")

        if not self.category:
            raise ValueError("Category cannot be empty")

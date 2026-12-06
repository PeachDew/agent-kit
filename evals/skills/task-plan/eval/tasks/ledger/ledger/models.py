"""The expense record."""
import datetime as dt
from dataclasses import dataclass


@dataclass(frozen=True)
class Expense:
    id: int
    date: dt.date
    amount_cents: int
    description: str

    def __post_init__(self):
        if self.id < 1:
            raise ValueError("id must be a positive integer")
        if self.amount_cents <= 0:
            raise ValueError("amount must be positive")
        if not self.description.strip():
            raise ValueError("description must not be empty")

    @property
    def month(self) -> str:
        """The expense's month as YYYY-MM."""
        return self.date.strftime("%Y-%m")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "date": self.date.isoformat(),
            "amount_cents": self.amount_cents,
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Expense":
        return cls(
            id=int(data["id"]),
            date=dt.date.fromisoformat(data["date"]),
            amount_cents=int(data["amount_cents"]),
            description=data["description"],
        )

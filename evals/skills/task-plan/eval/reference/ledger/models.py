"""The expense record."""
import datetime as dt
import re
from dataclasses import dataclass

DEFAULT_CATEGORY = "uncategorized"
_CATEGORY = re.compile(r"[a-z0-9-]{1,20}")


def valid_category(name: str) -> bool:
    """1 to 20 characters, each a lowercase ASCII letter, a digit, or a hyphen."""
    return isinstance(name, str) and _CATEGORY.fullmatch(name) is not None


@dataclass(frozen=True)
class Expense:
    id: int
    date: dt.date
    amount_cents: int
    description: str
    category: str = DEFAULT_CATEGORY

    def __post_init__(self):
        if self.id < 1:
            raise ValueError("id must be a positive integer")
        if self.amount_cents <= 0:
            raise ValueError("amount must be positive")
        if not self.description.strip():
            raise ValueError("description must not be empty")
        if not valid_category(self.category):
            raise ValueError(f"invalid category: {self.category!r}")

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
            "category": self.category,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Expense":
        return cls(
            id=int(data["id"]),
            date=dt.date.fromisoformat(data["date"]),
            amount_cents=int(data["amount_cents"]),
            description=data["description"],
            category=data.get("category", DEFAULT_CATEGORY),
        )

from typing import Optional

from pydantic import BaseModel, root_validator, validator


class User(BaseModel):
    id: int
    email: str
    name: str
    nickname: Optional[str] = None

    class Config:
        orm_mode = True

    @validator("email", pre=True)
    def normalise_email(cls, v):
        if isinstance(v, str):
            return v.strip().lower()
        return v

    @root_validator
    def default_nickname(cls, values):
        if not values.get("nickname") and values.get("name"):
            values["nickname"] = values["name"].split()[0]
        return values

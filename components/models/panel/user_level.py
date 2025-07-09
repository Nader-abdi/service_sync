from pydantic import BaseModel


class UserLevel(BaseModel):
    id: int
    total_spent: int
    discount: int

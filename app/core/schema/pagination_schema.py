from typing import Generic, TypeVar
from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class PaginationResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    skip: int
    limit: int

    # Allows Pydantic to read data directly from SQLAlchemy object attributes (ORM mode).
    model_config = ConfigDict(from_attributes=True)

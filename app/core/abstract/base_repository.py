from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Any

from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.core.database import Base

T = TypeVar("T", bound=Base)

class BaseRepository(Generic[T], ABC):
    def __init__(self, db: Session):
        self.db = db

    @property
    @abstractmethod
    def model(self) -> type[T]:
        pass

    def find_all(
        self,
        skip: int | None = None,
        limit: int | None = None,
        order_by: str | None = None,
        descending: bool | None = False,
    ) -> list[T]:
        return self.find_by(skip, limit, order_by, descending)

    def find(self, entity_id: int) -> T | None:
        return self.db.get(self.model, entity_id)

    def find_one_by(self, **filters: Any) -> T | None:
        statement = select(self.model).filter_by(**filters).limit(1)
        return self.db.scalars(statement).first()

    def find_by(
            self,
            skip: int | None = 0,
            limit: int | None = 10,
            order_by: str | None = None,
            descending: bool | None = False,
            **filters: Any
    ) -> list[T]:
        statement = select(self.model)

        # Order by
        if order_by and hasattr(self.model, order_by):
            column = getattr(self.model, order_by)

            if descending:
                statement = statement.order_by(column.desc())
            else:
                statement = statement.order_by(column.asc())

        # Filters
        if filters:
            # éviter les valeurs None
            filters = {
                key: value
                for key, value in filters.items()
                if value is not None
            }
            statement = statement.filter_by(**filters)

        # Pagination
        if skip is not None and limit is not None:
            statement = statement.offset(skip).limit(limit)

        return list(self.db.scalars(statement).all())

    def count(self, **filters: Any) -> int:
        statement = select(func.count()).select_from(self.model)

        if filters:
            # éviter les valeurs None
            filters = {
                key: value
                for key, value in filters.items()
                if value is not None
            }
            statement = statement.filter_by(**filters)

        return self.db.scalar(statement) or 0

    def create(self, entity: T) -> T:
        self.db.add(entity)
        self.db.flush()
        self.db.refresh(entity)
        return entity

    def update(self, entity: T, data: dict[str, Any]) -> T:
        for key, value in data.items():
            if hasattr(entity, key):
                setattr(entity, key, value)

        self.db.flush()
        self.db.refresh(entity)
        return entity

    def delete(self, entity: T) -> None:
        self.db.delete(entity)
        self.db.flush()
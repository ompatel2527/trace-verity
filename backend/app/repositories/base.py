from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

ModelT = TypeVar("ModelT")


class Repository(Generic[ModelT]):
    def __init__(self, db: Session, model: type[ModelT]) -> None:
        self.db = db
        self.model = model

    def add(self, instance: ModelT) -> ModelT:
        self.db.add(instance)
        self.db.flush()
        return instance

    def get(self, item_id: str) -> ModelT | None:
        return self.db.get(self.model, item_id)

    def list_for_field(self, field_name: str, value: str) -> list[ModelT]:
        field = getattr(self.model, field_name)
        statement = select(self.model).where(field == value)
        return list(self.db.scalars(statement).all())

    def delete(self, instance: ModelT) -> None:
        self.db.delete(instance)
        self.db.flush()


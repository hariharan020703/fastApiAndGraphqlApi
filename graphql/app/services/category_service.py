from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.exceptions import ConflictError, NotFoundError
from app.models import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


def check_name_is_unique(db: Session, name: str, category_id: int | None = None) -> None:
    existing = db.scalar(select(Category).where(Category.name == name))
    if existing is not None and existing.id != category_id:
        raise ConflictError(f"Category with name '{name}' already exists")


def get_categories(db: Session) -> list[Category]:
    query = select(Category).options(selectinload(Category.products)).order_by(Category.id)
    return list(db.scalars(query))


def get_category(db: Session, category_id: int) -> Category:
    category = db.get(Category, category_id)
    if category is None:
        raise NotFoundError(f"Category with id {category_id} not found")
    return category


def create_category(db: Session, data: CategoryCreate) -> Category:
    check_name_is_unique(db, data.name)
    category = Category(name=data.name, description=data.description)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def update_category(db: Session, category_id: int, data: CategoryUpdate) -> Category:
    category = get_category(db, category_id)
    check_name_is_unique(db, data.name, category_id)
    category.name = data.name
    category.description = data.description
    db.commit()
    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> None:
    category = get_category(db, category_id)
    if category.products:
        raise ConflictError(f"Category with id {category_id} has products, so it cannot be deleted")
    db.delete(category)
    db.commit()

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.exceptions import NotFoundError
from app.models import Product
from app.schemas.product import ProductCreate, ProductUpdate
from app.services.category_service import get_category


def get_products(
    db: Session,
    category_id: int | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    search: str | None = None,
    skip: int = 0,
    limit: int | None = None,
) -> list[Product]:
    query = select(Product).options(joinedload(Product.category))

    if category_id is not None:
        query = query.where(Product.category_id == category_id)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    if max_price is not None:
        query = query.where(Product.price <= max_price)
    if search:
        query = query.where(Product.name.ilike(f"%{search}%"))

    query = query.order_by(Product.id).offset(skip)
    if limit is not None:
        query = query.limit(limit)

    return list(db.scalars(query))


def get_product(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if product is None:
        raise NotFoundError(f"Product with id {product_id} not found")
    return product


def count_products(db: Session) -> int:
    return db.scalar(select(func.count(Product.id)))


def create_product(db: Session, data: ProductCreate) -> Product:
    get_category(db, data.category_id)
    product = Product(
        name=data.name,
        description=data.description,
        price=data.price,
        stock=data.stock,
        category_id=data.category_id,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product_id: int, data: ProductUpdate) -> Product:
    product = get_product(db, product_id)
    get_category(db, data.category_id)
    product.name = data.name
    product.description = data.description
    product.price = data.price
    product.stock = data.stock
    product.category_id = data.category_id
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> None:
    product = get_product(db, product_id)
    db.delete(product)
    db.commit()

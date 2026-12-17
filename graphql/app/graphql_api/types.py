import strawberry


@strawberry.type
class CategoryType:
    id: int
    name: str
    description: str | None
    products: list["ProductType"]


@strawberry.type
class ProductType:
    id: int
    name: str
    description: str | None
    price: float
    stock: int
    category: CategoryType


@strawberry.input
class CategoryInput:
    name: str
    description: str | None = None


@strawberry.input
class ProductInput:
    name: str
    price: float
    stock: int
    category_id: int
    description: str | None = None

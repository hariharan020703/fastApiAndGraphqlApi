import strawberry

from app.graphql_api.types import CategoryType, ProductType
from app.services import category_service, product_service


@strawberry.type
class Query:
    @strawberry.field
    def products(self, info: strawberry.Info) -> list[ProductType]:
        return product_service.get_products(info.context["db"])

    @strawberry.field
    def product(self, info: strawberry.Info, id: int) -> ProductType | None:
        return product_service.get_product(info.context["db"], id)

    @strawberry.field
    def categories(self, info: strawberry.Info) -> list[CategoryType]:
        return category_service.get_categories(info.context["db"])

    @strawberry.field
    def category(self, info: strawberry.Info, id: int) -> CategoryType | None:
        return category_service.get_category(info.context["db"], id)

    @strawberry.field
    def products_by_category(self, info: strawberry.Info, category_id: int) -> list[ProductType]:
        return product_service.get_products(info.context["db"], category_id=category_id)

    @strawberry.field
    def products_by_price(self, info: strawberry.Info, max_price: float) -> list[ProductType]:
        return product_service.get_products(info.context["db"], max_price=max_price)

    @strawberry.field
    def product_count(self, info: strawberry.Info) -> int:
        return product_service.count_products(info.context["db"])

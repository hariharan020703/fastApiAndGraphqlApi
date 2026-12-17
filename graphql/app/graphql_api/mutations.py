import strawberry

from app.graphql_api.types import CategoryInput, CategoryType, ProductInput, ProductType
from app.schemas.category import CategoryCreate, CategoryUpdate
from app.schemas.product import ProductCreate, ProductUpdate
from app.services import category_service, product_service


@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_category(self, info: strawberry.Info, input: CategoryInput) -> CategoryType:
        data = CategoryCreate(**strawberry.asdict(input))
        return category_service.create_category(info.context["db"], data)

    @strawberry.mutation
    def update_category(self, info: strawberry.Info, id: int, input: CategoryInput) -> CategoryType:
        data = CategoryUpdate(**strawberry.asdict(input))
        return category_service.update_category(info.context["db"], id, data)

    @strawberry.mutation
    def delete_category(self, info: strawberry.Info, id: int) -> bool:
        category_service.delete_category(info.context["db"], id)
        return True

    @strawberry.mutation
    def create_product(self, info: strawberry.Info, input: ProductInput) -> ProductType:
        data = ProductCreate(**strawberry.asdict(input))
        return product_service.create_product(info.context["db"], data)

    @strawberry.mutation
    def update_product(self, info: strawberry.Info, id: int, input: ProductInput) -> ProductType:
        data = ProductUpdate(**strawberry.asdict(input))
        return product_service.update_product(info.context["db"], id, data)

    @strawberry.mutation
    def delete_product(self, info: strawberry.Info, id: int) -> bool:
        product_service.delete_product(info.context["db"], id)
        return True

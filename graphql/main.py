import strawberry
from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter

@strawberry.type
class Product:
    id: int
    name: str
    price: float

@strawberry.input
class ProductInput:
    name:str
    price:float

products = [
    Product(id=1, name="Laptop", price=55000),
    Product(id=2, name="Mobile", price=25000),
    Product(id=3, name="Keyboard", price=1500)
]

@strawberry.type
class Query:

    @strawberry.field
    def get_products(self) -> list[Product]:
        return products

    @strawberry.field
    def get_product(self, product_id: int) -> Product | None:
        for product in products:
            if product.id == product_id:
                return product
        return None

@strawberry.type
class Mutation:

    @strawberry.mutation
    def create_product(self, input: ProductInput) -> Product:
        new_product = Product(
            id=len(products) + 1,
            name=input.name,
            price=input.price
        )
        products.append(new_product)
        return new_product

    @strawberry.mutation
    def update_product( self, product_id: int, input: ProductInput) -> Product | None:
        for product in products:
            if product.id == product_id:
                product.name = input.name
                product.price = input.price
                return product
        return None

    @strawberry.mutation
    def delete_product(self, product_id: int) -> bool:
        for product in products:
            if product.id == product_id:
                products.remove(product)
                return True
        return False

schema = strawberry.Schema(query=Query, mutation=Mutation)

graphql_app = GraphQLRouter(schema)

app = FastAPI()

app.include_router(graphql_app, prefix="/graphql")

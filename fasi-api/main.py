
from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    Header,
    Query,
    status
)
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="Product Management API",
    description="FastAPI CRUD API covering REST API concepts",
    version="1.0.0"
)

origins = [
    "http://localhost:5173",
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-API-Token"]
)

class Product(BaseModel):
    name: str = Field(min_length=3, max_length=50)
    price: float = Field(gt=0)
    quantity: int = Field(gt=0)
    category: str = Field(min_length=2)
    description: str | None = None


class ProductResponse(Product):
    id: int

products = []
next_id = 1

def get_current_user(
    token: str | None = Header(default=None, alias="X-API-Token")
):
    if token != "secret-token":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing authentication token"
        )

    return {
        "user_id": 101,
        "username": "admin"
    }

@app.post(
    "/products",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product: Product,
    current_user: dict = Depends(get_current_user)
):
    global next_id

    new_product = {
        "id": next_id,
        **product.model_dump()
    }

    products.append(new_product)
    next_id += 1

    return new_product

@app.get("/products", response_model=list[ProductResponse])
def get_products(
    category: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, gt=0, le=100),
    current_user: dict = Depends(get_current_user)
):
    filtered_products = products

    if category:
        filtered_products = [
            product for product in products
            if product["category"].lower() == category.lower()
        ]

    return filtered_products[skip:skip + limit]

@app.get(
    "/products/{product_id}",
    response_model=ProductResponse
)
def get_product(
    product_id: int,
    current_user: dict = Depends(get_current_user)
):
    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Product not found"
    )

@app.put(
    "/products/{product_id}",
    response_model=ProductResponse
)
def update_product(
    product_id: int,
    updated_product: Product,
    current_user: dict = Depends(get_current_user)
):
    for index, product in enumerate(products):

        if product["id"] == product_id:

            products[index] = {
                "id": product_id,
                **updated_product.model_dump()
            }

            return products[index]

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Product not found"
    )

@app.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    current_user: dict = Depends(get_current_user)
):
    for index, product in enumerate(products):

        if product["id"] == product_id:

            deleted_product = products.pop(index)

            return {
                "message": "Product deleted successfully",
                "product": deleted_product
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Product not found"
    )

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Product API is running"
    }

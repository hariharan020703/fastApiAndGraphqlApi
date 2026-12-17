from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app import models
from app.database import Base, engine
from app.exceptions import ConflictError, NotFoundError
from app.graphql_api.schema import graphql_router
from app.routes import categories, products

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Product Management API",
    description="Manage products and categories using REST and GraphQL.",
    version="1.0.0",
)

app.include_router(categories.router)
app.include_router(products.router)
app.include_router(graphql_router, prefix="/graphql")


@app.exception_handler(NotFoundError)
def handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(ConflictError)
def handle_conflict(request: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "Product Management API is running"}

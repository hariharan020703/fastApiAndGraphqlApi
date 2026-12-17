# Product Management API

A learning project that serves the same product catalogue through a **REST API** and a **GraphQL API**.
Both APIs share one SQLite database and one set of business rules. The project also shows how the
**N+1 query problem** happens and how to fix it.

## Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.11+ | Language |
| FastAPI | REST API framework, Swagger and ReDoc docs |
| Strawberry GraphQL | GraphQL schema, queries and mutations |
| SQLAlchemy 2.0 | ORM: Python classes mapped to database tables |
| SQLite | Database stored in the file `products.db` |
| Pydantic | Validates request data |
| Uvicorn | Development server |
| Pytest | Runs the automated tests |
| HTTPX | Powers FastAPI's `TestClient` |
| pytest-cov | Measures test coverage |

## Project Structure

```text
graphql/
├── app/
│   ├── main.py                    creates the app, connects routers and error handlers
│   ├── database.py                engine, session, Base, get_db
│   ├── exceptions.py              NotFoundError, ConflictError
│   ├── models/
│   │   ├── category.py            categories table
│   │   └── product.py             products table
│   ├── schemas/
│   │   ├── category.py            Pydantic models for category requests and responses
│   │   └── product.py             Pydantic models for product requests and responses
│   ├── services/
│   │   ├── category_service.py    business logic for categories
│   │   └── product_service.py     business logic for products
│   ├── routes/
│   │   ├── categories.py          REST endpoints /api/categories
│   │   └── products.py            REST endpoints /api/products
│   └── graphql_api/
│       ├── types.py               ProductType, CategoryType, input types
│       ├── queries.py             GraphQL queries
│       ├── mutations.py           GraphQL mutations
│       └── schema.py              Strawberry schema and /graphql router
├── tests/
│   ├── conftest.py                shared fixtures: test database, client, sample data
│   ├── test_categories.py         REST category tests
│   ├── test_products.py           REST product tests
│   ├── test_graphql.py            GraphQL tests
│   ├── test_mocking.py            unit tests with mocks
│   └── test_n_plus_one.py         SQL query-count test
├── pytest.ini
├── products.db                    created automatically on first start
├── requirements.txt
├── .gitignore
└── README.md
```

The GraphQL folder is named `graphql_api` instead of `graphql` because Strawberry depends on a library
that is also imported as `graphql`. A folder with the same name could hide that library and break imports.

## How It Works

```text
REST request     ──► routes/      ──┐
                                    ├──► services/ ──► models/ + Session ──► products.db
GraphQL request  ──► graphql_api/ ──┘
```

1. A request arrives at a REST route or a GraphQL resolver.
2. FastAPI calls `get_db()` and gives the handler a database session (dependency injection).
3. The handler calls a **service** function. All business rules live in the services, so REST and GraphQL
   behave the same way.
4. The service uses SQLAlchemy to read or write the database, then the session is closed.

Errors are raised in the services as `NotFoundError` or `ConflictError`.
REST turns them into `404` and `409` responses in `main.py`.
GraphQL returns them in the `errors` list of the response.

## Setup

Open PowerShell in the `graphql` folder.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks the activation script, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Run

```powershell
uvicorn app.main:app --reload
```

| URL | What you get |
|---|---|
| http://127.0.0.1:8000/ | Welcome message |
| http://127.0.0.1:8000/docs | Swagger UI (try every REST endpoint in the browser) |
| http://127.0.0.1:8000/redoc | ReDoc documentation |
| http://127.0.0.1:8000/graphql | GraphiQL (write and run GraphQL queries in the browser) |

The tables are created automatically when the app starts. `create_all` only creates missing tables. It does
not change tables that already exist, so if you change a model, stop the server and delete `products.db`.

## Configuration

Settings are read from environment variables.

| Variable | Default | Meaning |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./products.db` | Database location |
| `SQL_ECHO` | `false` | Set to `true` to print every SQL query in the terminal |

```powershell
$env:SQL_ECHO = "true"
uvicorn app.main:app --reload
```

To turn it off again:

```powershell
Remove-Item Env:SQL_ECHO
```

## Database Structure

### categories

| Column | Type | Rules |
|---|---|---|
| id | Integer | Primary key |
| name | String(100) | Required, unique |
| description | String(500) | Optional |

### products

| Column | Type | Rules |
|---|---|---|
| id | Integer | Primary key |
| name | String(200) | Required |
| description | String(1000) | Optional |
| price | Float | Required, must be greater than 0 |
| stock | Integer | Required, cannot be negative |
| category_id | Integer | Required, foreign key to `categories.id` |
| created_at | DateTime | Set automatically when the product is created |
| updated_at | DateTime | Set automatically when the product is changed |

### Relationship

- One category has many products: `category.products`
- Each product belongs to one category: `product.category`
- A category that still has products cannot be deleted.

The rules are checked twice: by Pydantic before the request reaches the service, and by the database itself
(`CHECK`, `UNIQUE`, `FOREIGN KEY`). SQLite only enforces foreign keys when `PRAGMA foreign_keys=ON` is run on each
connection, which `database.py` does.

## REST API

### Endpoints

| Method | URL | Description | Success |
|---|---|---|---|
| POST | `/api/categories` | Create a category | 201 |
| GET | `/api/categories` | List all categories | 200 |
| GET | `/api/categories/{id}` | Get one category | 200 |
| PUT | `/api/categories/{id}` | Update a category | 200 |
| DELETE | `/api/categories/{id}` | Delete a category | 204 |
| POST | `/api/products` | Create a product | 201 |
| GET | `/api/products` | List products with filters and pagination | 200 |
| GET | `/api/products/{id}` | Get one product | 200 |
| PUT | `/api/products/{id}` | Update a product | 200 |
| DELETE | `/api/products/{id}` | Delete a product | 204 |

`PUT` replaces the whole record, so send every required field.

### Product filters

| Parameter | Example | Meaning |
|---|---|---|
| `category_id` | `1` | Only products in this category |
| `min_price` | `100` | Price greater than or equal to this value |
| `max_price` | `1000` | Price less than or equal to this value |
| `search` | `lap` | Product name contains this text (case-insensitive) |
| `skip` | `0` | Number of products to skip (default 0) |
| `limit` | `10` | Number of products to return, 1 to 100 (default 10) |

### Error responses

| Status | When |
|---|---|
| 404 Not Found | The category or product id does not exist |
| 409 Conflict | Duplicate category name, or deleting a category that still has products |
| 422 Unprocessable Entity | Invalid input: empty name, price 0 or less, negative stock, wrong data type, bad query parameter |

### Examples (PowerShell)

Create sample data:

```powershell
$api = "http://127.0.0.1:8000/api"

Invoke-RestMethod -Method Post -Uri "$api/categories" -ContentType "application/json" -Body '{"name": "Electronics", "description": "Gadgets and devices"}'
Invoke-RestMethod -Method Post -Uri "$api/categories" -ContentType "application/json" -Body '{"name": "Books"}'

Invoke-RestMethod -Method Post -Uri "$api/products" -ContentType "application/json" -Body '{"name": "Laptop", "price": 55000, "stock": 5, "category_id": 1}'
Invoke-RestMethod -Method Post -Uri "$api/products" -ContentType "application/json" -Body '{"name": "Mouse", "price": 499, "stock": 50, "category_id": 1}'
Invoke-RestMethod -Method Post -Uri "$api/products" -ContentType "application/json" -Body '{"name": "Python Book", "price": 799, "stock": 10, "category_id": 2}'
```

Read, filter, update and delete:

```powershell
Invoke-RestMethod "$api/products"
Invoke-RestMethod "$api/products?category_id=1&min_price=100&max_price=1000&skip=0&limit=10"
Invoke-RestMethod "$api/products?search=book"
Invoke-RestMethod "$api/products/1"

Invoke-RestMethod -Method Put -Uri "$api/products/2" -ContentType "application/json" -Body '{"name": "Wireless Mouse", "price": 599, "stock": 40, "category_id": 1}'

Invoke-RestMethod -Method Delete -Uri "$api/products/2"
```

Example response for `GET /api/products/1`:

```json
{
  "id": 1,
  "name": "Laptop",
  "description": null,
  "price": 55000.0,
  "stock": 5,
  "category_id": 1,
  "created_at": "2026-12-17T12:45:10.123456",
  "updated_at": "2026-12-17T12:45:10.123456",
  "category": { "id": 1, "name": "Electronics", "description": "Gadgets and devices" }
}
```

## GraphQL API

Open http://127.0.0.1:8000/graphql and paste any example below.
GraphQL field names use camelCase, for example `category_id` becomes `categoryId`.

### Queries

```graphql
query {
  products {
    id
    name
    price
    category {
      id
      name
    }
  }
}
```

```graphql
query {
  product(id: 1) { id name description price stock category { name } }
  categories { id name products { id name } }
  category(id: 1) { name products { name price } }
  productsByCategory(categoryId: 1) { name price }
  productsByPrice(maxPrice: 1000) { name price }
  productCount
}
```

### Mutations

The ids below assume you ran the REST examples above first, in order. If your data is different, use the ids
returned by your own create calls.

```graphql
mutation {
  createCategory(input: { name: "Toys", description: "Games and toys" }) {
    id
    name
  }
}
```

```graphql
mutation {
  createProduct(input: { name: "Robot", price: 2999, stock: 3, categoryId: 3 }) {
    id
    name
    category { name }
  }
}
```

```graphql
mutation {
  updateProduct(id: 4, input: { name: "Big Robot", price: 3999, stock: 2, categoryId: 3 }) {
    id
    name
    price
  }
}
```

```graphql
mutation {
  updateCategory(id: 3, input: { name: "Toys & Games" }) { id name }
}
```

```graphql
mutation {
  deleteProduct(id: 4)
}
```

```graphql
mutation {
  deleteCategory(id: 3)
}
```

### Errors in GraphQL

GraphQL always answers with status 200. Problems are listed in `errors`:

```json
{
  "data": { "product": null },
  "errors": [{ "message": "Product with id 99 not found", "path": ["product"] }]
}
```

Strawberry also prints each GraphQL error with its traceback in the server terminal. That is normal.

## The N+1 Query Problem

### What it is

Look at this query:

```graphql
query {
  products { id name category { name } }
}
```

Without care, SQLAlchemy runs:

1. **1 query** to get all products.
2. Then, for each product, **1 more query** to get its category, the first time `product.category` is used.

That is `1 + N` queries. With 50 products in 50 categories, one request runs 51 queries.

SQLAlchemy remembers objects it has already loaded in a session (the identity map). So the extra queries are
really one per **different** category: 100 products spread over 10 categories cause `1 + 10` queries.

### The fix: eager loading

The services tell SQLAlchemy to load related data **together** with the main query:

```python
select(Product).options(joinedload(Product.category))
```

```python
select(Category).options(selectinload(Category.products))
```

| Loader | Used for | SQL it runs |
|---|---|---|
| `joinedload` | product → category (many-to-one) | One query with a `LEFT OUTER JOIN` |
| `selectinload` | category → products (one-to-many) | A second query: `WHERE category_id IN (...)` |

`joinedload` suits many-to-one because each product row gets exactly one category.
`selectinload` suits one-to-many because a join would repeat the category data for every product.

The REST API benefits too: every product response includes its `category`, so `GET /api/products` uses the
same eager loading.

### Measured results

Number of SQL queries for one GraphQL request:

| Products | Categories | `products { category }` before | after | `categories { products }` before | after |
|---|---|---|---|---|---|
| 5 | 5 | 6 | **1** | 6 | **2** |
| 20 | 20 | 21 | **1** | 21 | **2** |
| 50 | 50 | 51 | **1** | 51 | **2** |
| 100 | 10 | 11 | **1** | 11 | **2** |

Before the fix, the number of queries grows with the data. After the fix, it stays the same.

SQL after the fix for the `products` query (one statement):

```sql
SELECT products.id, products.name, ..., categories_1.id, categories_1.name, categories_1.description
FROM products LEFT OUTER JOIN categories AS categories_1 ON categories_1.id = products.category_id
ORDER BY products.id
```

SQL before the fix (one extra statement per category):

```sql
SELECT products.id, products.name, ... FROM products ORDER BY products.id
SELECT categories.id, categories.name, categories.description FROM categories WHERE categories.id = ?
SELECT categories.id, categories.name, categories.description FROM categories WHERE categories.id = ?
SELECT categories.id, categories.name, categories.description FROM categories WHERE categories.id = ?
...
```

### See it yourself

1. Start the server with SQL logging on:

   ```powershell
   $env:SQL_ECHO = "true"
   uvicorn app.main:app --reload
   ```

2. Create a few products, each in a **different** category (Swagger or the PowerShell examples above).
3. Run the `products { id name category { name } }` query in GraphiQL. The terminal shows **one** `SELECT` with
   `LEFT OUTER JOIN`.
4. In `app/services/product_service.py`, change

   ```python
   query = select(Product).options(joinedload(Product.category))
   ```

   to

   ```python
   query = select(Product)
   ```

   and save. Uvicorn reloads automatically.
5. Run the same query again. The terminal now shows one `SELECT ... FROM categories WHERE categories.id = ?`
   for every category. That is the N+1 problem.
6. Undo the change.

## Automated Tests

### Run

```powershell
pytest
pytest -v
pytest --cov=app --cov-report=term-missing
pytest tests/test_graphql.py
pytest -k "404"
```

| Command | What it does |
|---|---|
| `pytest` | Runs every test |
| `pytest -v` | Shows each test name and its result |
| `pytest --cov=app --cov-report=term-missing` | Also shows coverage and the line numbers that no test ran |
| `pytest tests/test_graphql.py` | Runs one file |
| `pytest -k "404"` | Runs only tests whose name contains `404` |

Current result: **33 passed**, **93% coverage** of `app/`.

You will also see one `StarletteDeprecationWarning` about `httpx`. It comes from the Starlette library, not from
this project, and does not affect the results.

### How the tests are set up (`conftest.py`)

| Fixture | What it gives a test |
|---|---|
| `engine` | A new, empty in-memory SQLite database with foreign keys switched on |
| `client` | A `TestClient` connected to that database through `app.dependency_overrides[get_db]` |
| `category` | One category, "Electronics", created through the API |
| `product` | One product, "Laptop", inside that category |

- Every test gets its **own fresh database**, so tests never affect each other and never touch `products.db`.
- `DATABASE_URL` is set to `sqlite://` before the app is imported, because `main.py` creates tables at import time.
- `StaticPool` keeps one shared connection. Without it, every new connection to an in-memory database would see
  a different, empty database.
- GraphQL gets its session from the same `get_db`, so one override covers REST and GraphQL.

### What is tested

| File | Tests | Valid requests | Invalid requests |
|---|---|---|---|
| `test_categories.py` | 7 | create, list, update, delete empty category | duplicate name (409), empty name (422), delete category with products (409) |
| `test_products.py` | 8 (17 cases) | create, filters, update, delete | bad price or stock (422), unknown product (404), unknown category (404), bad query params (422) |
| `test_graphql.py` | 5 | `products` query, `createProduct`, GraphQL and REST share data | negative price, unknown product id |
| `test_mocking.py` | 2 | | service with a fake session, route with a fake service |
| `test_n_plus_one.py` | 1 (2 cases) | `products` query runs exactly 1 SQL query for 5 and 50 products | |

`@pytest.mark.parametrize` runs the same test with different inputs, so 23 test functions produce 33 test cases.

### API tests and unit tests

- **API tests** (categories, products, GraphQL, N+1) send real requests through the whole app to a real test
  database.
- **Unit tests** (`test_mocking.py`) check one piece alone:
  - `MagicMock` replaces the database session, so `get_product` is tested without any database.
  - `monkeypatch` replaces `product_service.get_product`, so the route and the 404 handler are tested without the
    real service.

### What coverage does not include

| Lines not run | Why |
|---|---|
| `database.py` `get_db` | Tests replace it with `override_get_db` |
| GraphQL `categories`, `category`, `productsByCategory`, `productsByPrice`, `productCount` | Only `products` and `product` are tested; the others call the same, already tested services |
| GraphQL mutations except `createProduct` | Same reason |
| `main.py` home route | Not part of the product API |
| `product_service.count_products` | Only used by the untested `productCount` query |

Coverage shows which lines ran, not that they are correct. A line can run in a test whose asserts never check
its result.

### VS Code

The workspace settings in `.vscode/` enable pytest and use `graphql/.venv`.

- **Testing panel** (beaker icon): run or debug a single test with one click.
- **Run and Debug panel**:
  - **Debug API** starts the server with SQL logging and stops at your breakpoints.
  - **Debug All Tests** runs pytest under the debugger.
- If tests are not found, run **Python: Select Interpreter** and pick `graphql\.venv\Scripts\python.exe`.

## Manual Testing Checklist

Use Swagger (`/docs`) for REST and GraphiQL (`/graphql`) for GraphQL.

REST:

- [ ] Create two categories, then create the same name again and get **409**.
- [ ] Create a product with `price: 0`, `price: -5` or `stock: -1` and get **422**.
- [ ] Create a product with `category_id: 999` and get **404**.
- [ ] `GET /api/products/999` returns **404**.
- [ ] Try each filter: `category_id`, `min_price`, `max_price`, `search`, `skip`, `limit`.
- [ ] `limit=0` or `limit=101` returns **422**.
- [ ] Delete a category that has products and get **409**. Delete an empty category and get **204**.

GraphQL:

- [ ] Run all 7 queries: `products`, `product`, `categories`, `category`, `productsByCategory`, `productsByPrice`,
      `productCount`.
- [ ] Run all 6 mutations: `createCategory`, `updateCategory`, `deleteCategory`, `createProduct`, `updateProduct`,
      `deleteProduct`.
- [ ] `createProduct` with a negative price returns an error message.

Both APIs share one database:

- [ ] Create a product with a GraphQL mutation, then see it in `GET /api/products`.
- [ ] Create a product with REST, then see `productCount` go up in GraphQL.

N+1:

- [ ] Follow the steps in **See it yourself** and compare the SQL logs.

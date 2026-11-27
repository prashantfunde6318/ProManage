# ProManage – Inventory & Order Management API

A portfolio-ready backend project for a small/medium business. Built with Python, Django, Django REST Framework and MySQL.

## Business problem
Businesses need one place to maintain a product catalogue, monitor warehouse stock, manage customers, create orders, and track fulfilment. ProManage provides a REST API for those workflows.

## Main features
- JWT authentication (access and refresh tokens)
- Custom user roles: Admin, Manager and Staff
- Product and category management
- SKU uniqueness, stock quantities and reorder levels
- Low-stock endpoint and stock movement history model
- Customer management
- Order creation with server-side price snapshots
- Transactional stock deduction and insufficient-stock validation
- Order status workflow: Pending → Confirmed → Shipped → Delivered; cancellation restores stock
- Dashboard metrics
- Search, filtering, ordering and pagination
- Swagger / OpenAPI documentation

## Tech stack
Python 3.11+, Django 5.2, Django REST Framework, MySQL 8+, Simple JWT, django-filter, drf-spectacular.

## Setup (Windows PowerShell)

1. Install Python 3.11 or newer and MySQL 8.
2. Create a database:
   ```sql
   CREATE DATABASE promanage_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. Create and activate a virtual environment:
   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
4. Install packages:
   ```powershell
   pip install -r requirements.txt
   ```
   If `mysqlclient` fails on Windows, install the MySQL Connector/C build prerequisites or use a compatible Python version and the official mysqlclient Windows wheels.
5. Copy `.env.example` to `.env` and update your MySQL password and secret key.
6. Run migrations and create an admin:
   ```powershell
   python manage.py makemigrations accounts inventory orders
   python manage.py migrate
   python manage.py createsuperuser
   ```
7. Start the server:
   ```powershell
   python manage.py runserver
   ```

## Authentication
Create a JWT token:
`POST /api/auth/token/`

Example body:
```json
{"username":"your_username","password":"your_password"}
```
Use the returned `access` token as:
`Authorization: Bearer YOUR_ACCESS_TOKEN`

Refresh:
`POST /api/auth/token/refresh/`

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/token/` | Obtain JWT tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET/POST | `/api/categories/` | List/create categories |
| GET/POST | `/api/products/` | List/create products |
| GET | `/api/products/low_stock/` | Find products at/below reorder level |
| POST | `/api/products/{id}/adjust_stock/` | Record stock IN/OUT |
| GET/POST | `/api/customers/` | List/create customers |
| GET/POST | `/api/orders/` | List/create orders |
| POST | `/api/orders/{id}/update_status/` | Change order status |
| GET | `/api/dashboard/` | Business dashboard metrics |
| GET | `/api/docs/` | Swagger UI |
| GET | `/api/schema/` | OpenAPI schema |

All API routes require JWT authentication except token endpoints and API documentation. Product/category write operations require Admin or Manager. For a production deployment, add stronger object-level policies, audit logging, rate limiting, HTTPS, environment-specific settings and automated tests.

## Example: create an order
```json
{
  "customer": 1,
  "notes": "Deliver before Friday",
  "items": [
    {"product": 1, "quantity": 2},
    {"product": 3, "quantity": 1}
  ]
}
```
The API checks stock, saves the order, snapshots current product prices, deducts stock and records stock movements in a database transaction.

## Suggested GitHub description
ProManage is a Django REST Framework and MySQL inventory/order management API featuring JWT authentication, role-based permissions, stock tracking, transactional order processing, low-stock alerts and dashboard analytics.

## Resume bullet (use after you run and verify it)
**ProManage – Inventory & Order Management REST API** | Python, Django, DRF, MySQL, JWT
- Developed a RESTful backend to manage products, categories, customers, inventory and order fulfilment.
- Implemented JWT authentication, role-based permissions, search, filtering, pagination and Swagger API documentation.
- Built transactional order processing with stock validation, automatic inventory deduction, cancellation restocking and low-stock reporting.


## Running automated tests

Run all project tests:

```powershell
python manage.py test
```

The project currently includes 6 automated API authentication tests:
- Products API authentication
- Categories API authentication
- Low-stock API authentication
- Orders API authentication
- Customers API authentication
- Dashboard API authentication

Expected result: 6 tests passed.

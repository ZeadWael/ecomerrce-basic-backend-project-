# E-commerce backend

A basic online store API built with Django and Django REST Framework. There is no
front end; products and orders are managed in the Django admin. Payments are
simulated: no card details are collected and no money moves.

## Setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # then set DJANGO_SECRET_KEY in .env
python manage.py migrate
python manage.py seed_products
python manage.py createsuperuser
python manage.py runserver
```

- Admin panel: http://127.0.0.1:8000/admin/
- Browsable API: http://127.0.0.1:8000/api/products/

Run the tests with `python manage.py test apps`.

## Endpoints

Send `Authorization: Bearer <access token>` on requests that need login.

| Method | URL | Purpose | Access |
|---|---|---|---|
| POST | `/api/auth/register/` | Create an account | anyone |
| POST | `/api/auth/login/` | Get access and refresh tokens | anyone |
| POST | `/api/auth/refresh/` | Renew the access token | anyone |
| GET, PATCH | `/api/auth/profile/` | Your profile | user |
| GET, POST, PATCH, DELETE | `/api/auth/addresses/` | Your addresses | user |
| GET | `/api/categories/`, `/api/products/` | Browse | anyone |
| POST, PATCH, DELETE | `/api/categories/`, `/api/products/` | Manage the catalog | staff |
| GET, DELETE | `/api/cart/` | View or empty the cart | user |
| POST | `/api/cart/items/` | Add `{product, quantity}` | user |
| PATCH, DELETE | `/api/cart/items/<id>/` | Change or remove an item | user |
| POST | `/api/orders/` | Check out with `{address}` | user |
| GET | `/api/orders/` | Order history | user |
| POST | `/api/orders/<id>/cancel/` | Cancel a pending order | user |
| POST | `/api/orders/<id>/status/` | Change status `{status}` | staff |
| POST | `/api/payments/` | Pay `{order, method: card or cod}` | user |
| GET | `/api/payments/` | Your payments | user |

Product filters: `?category=books&min_price=100&max_price=500&in_stock=true&search=django&ordering=price`

## Order flow

`pending` → `paid` (card) or `confirmed` (cash on delivery) → `shipped` → `delivered`

Customers can cancel while pending. Staff can cancel any time before shipping;
stock is returned and a completed payment is marked refunded.

## Before going live

This is a development setup. A real deployment needs PostgreSQL, rate limiting on
login and registration, a production web server, static file hosting and a real
payment provider.

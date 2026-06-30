# Django Sales Management API

A complete RESTful backend API for an online sales management system, built with Django and Django REST Framework. Developed as a university course project for IE221 – Python Programming Techniques at the University of Information Technology (UIT).

## Overview

This project implements a full-featured e-commerce backend supporting user authentication, product catalog management, shopping cart, order processing with coupon integration, product reviews, wishlists, and an admin analytics dashboard.

## Tech Stack

- **Language:** Python 3.x
- **Framework:** Django 4.2
- **API:** Django REST Framework 3.14
- **Authentication:** JWT (djangorestframework-simplejwt)
- **Database:** SQLite (via Django ORM)
- **Filtering:** django-filter
- **Testing:** Postman (manual)

## Architecture

The project follows Django's MVT (Model–View–Template) pattern, organized into 8 independent Django apps:

| App | Responsibility |
|---|---|
| `users` | Authentication, JWT tokens, user profiles |
| `products` | Product catalog and categories |
| `orders` | Order processing with coupon integration |
| `cart` | Shopping cart management |
| `reviews` | Product ratings and reviews |
| `coupons` | Discount coupon system |
| `wishlist` | User wishlist functionality |
| `dashboard` | Admin statistics and revenue analytics |

## Database Schema

10 tables with proper foreign key relationships:

```
User ──┬── Order ──── OrderItem ──── Product ──── Category
       ├── Cart ───── CartItem
       ├── Review
       └── Wishlist

Coupon ──── Order
```

## Key Features

- JWT-based authentication with token blacklisting on logout
- Role-based permissions (Admin / Customer)
- Product search and filtering (by category, price, name)
- Shopping cart with quantity management
- Order placement with automatic stock validation
- **Coupon system** — percentage or fixed-amount discounts with usage limits, integrated directly into the order creation flow
- Product reviews (1–5 star rating, one review per user per product)
- Wishlist for saving favorite products
- Admin dashboard with revenue-by-month and top-selling products analytics

## API Summary

48 REST API endpoints across 8 resource groups:

| Resource | Endpoints | Description |
|---|---|---|
| Users | 8 | Register, login, JWT refresh, logout, profile |
| Products | 10 | CRUD for products and categories |
| Orders | 6 | Place order, cancel, update status |
| Cart | 5 | Add/update/remove cart items |
| Reviews | 5 | CRUD for product reviews |
| Coupons | 5 | CRUD + apply coupon |
| Wishlist | 4 | Add/remove/check wishlist items |
| Dashboard | 5 | Admin-only analytics |

All endpoints return JSON. Protected endpoints require:
```
Authorization: Bearer <access_token>
```

## Getting Started

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
git clone https://github.com/<username>/django-sales-management-api.git
cd django-sales-management-api

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

### Sample Data

To populate the database with sample users, products, and coupons:

```bash
python seed_data.py
```

Default test accounts:
| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Customer | `khach1` | `123456` |

## Project Structure

```
.
├── config/          # Project settings and root URL configuration
├── users/           # Authentication & user management
├── products/        # Product catalog
├── orders/          # Order processing
├── cart/            # Shopping cart
├── reviews/         # Product reviews
├── coupons/         # Discount coupons
├── wishlist/        # Wishlist
├── dashboard/        # Admin analytics
├── manage.py
└── requirements.txt
```

## Testing

All 48 endpoints were manually tested using Postman, covering both success and error cases (invalid tokens, expired coupons, insufficient stock, permission checks, etc.).

## Limitations

- No real payment gateway integration (e.g., VNPay, MoMo)
- No email notifications for order confirmation
- SQLite is suitable for development only; PostgreSQL is recommended for production deployment

## License

This project was developed for educational purposes as part of a university coursework assignment.

## Acknowledgments

Built with assistance from Claude (Anthropic) for code structuring and Django REST Framework syntax guidance. Database design, business logic, and feature integration were independently designed and implemented by the project team.

# Finance System — Python Backend

A role-based personal finance tracking REST API built with Django and
Django REST Framework. Built as a backend assessment project.

---

## Tech Stack

| Tool | Version | Purpose |
|---|---|---|
| Python | 3.10+ | Language |
| Django | 4.x | Web framework |
| Django REST Framework | 3.x | REST API layer |
| djangorestframework-simplejwt | 5.x | JWT authentication |
| django-filter | 23.x | Query param filtering |
| drf-spectacular | 0.x | Auto API documentation |
| SQLite | — | Database |

---

## Setup Instructions

### 1. Clone and enter the project
```bash
git clone https://github.com/TheAyushThakur/Finance_System_Zorvyn.git
cd finance_system_zorvyn
```

### 2. Create and activate virtual environment
```bash
python -m venv venv

# Mac/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create environment file
Create a `.env` file in the project root:
```
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### 5. Run migrations
```bash
python manage.py migrate
```

### 6. Create a superuser (admin account)
```bash
python manage.py createsuperuser
```

### 7. Run the server
```bash
python manage.py runserver
```

---

## API Documentation

Interactive documentation is available once the server is running:

- **Swagger UI** → http://127.0.0.1:8000/api/docs/
- **ReDoc** → http://127.0.0.1:8000/api/redoc/
- **Django Admin** → http://127.0.0.1:8000/admin/

---

## Roles

| Role | Capabilities |
|---|---|
| Viewer | Manage own records and view summary |
| Analyst | Everything Viewer can do, plus category breakdown, monthly analytics and recent activities |
| Admin |View all users' records and manage users, their roles and own records|

---

## API Endpoints

### Authentication
| Method | URL | Auth | Description |
|---|---|---|---|
| POST | /api/auth/register/ | None | Create account |
| POST | /api/auth/login/ | None | Login, returns tokens |
| POST | /api/auth/logout/ | Viewer | Blacklist refresh token |
| POST | /api/auth/token/refresh/ | Refresh token | Get new access token |
| GET | /api/auth/profile/ | Viewer | View own profile |
| PUT/PATCH | /api/auth/profile/ | Viewer | Update own profile |
| GET | /api/auth/users/ | Admin | List all users |
| PATCH | /api/auth/users/<id>/role/ | Admin | Change a user's role |

### Categories
| Method | URL | Auth | Description |
|---|---|---|---|
| GET | /api/categories/ | Viewer/Admin | List categories |
| POST | /api/categories/ | Viewer | Create category |
| GET | /api/categories/<id>/ | Viewer/Admin | Get single category |
| PUT/PATCH | /api/categories/<id>/ | Viewer | Update category |
| DELETE | /api/categories/<id>/ | Viewer | Delete category |

### Transactions
| Method | URL | Auth | Description |
|---|---|---|---|
| GET | /api/transactions/ | Viewer/Admin | List transactions (paginated) |
| POST | /api/transactions/ | Viewer | Create transaction |
| GET | /api/transactions/<id>/ | Viewer/Admin | Get single transaction |
| PUT/PATCH | /api/transactions/<id>/ | Viewer | Update transaction |
| DELETE | /api/transactions/<id>/ | Viewer | Delete transaction |

### Analytics
| Method | URL | Auth | Description |
|---|---|---|---|
| GET | /api/analytics/summary/ | Viewer | Income, expenses, balance |
| GET | /api/analytics/by-category/ | Analyst | Breakdown per category |
| GET | /api/analytics/monthly/ | Analyst | Month-by-month totals |
| GET | /api/analytics/recent/ | Analyst | Last N transactions |

---

## Filtering & Pagination

### Transactions
```
?transaction_type=income|expense
?category=<id>
?date_from=YYYY-MM-DD
?date_to=YYYY-MM-DD
?min_amount=100
?max_amount=500
?search=<term>
?ordering=-date
?page=2&page_size=20
```

### Categories
```
?category_type=income|expense
?search=<term>
?ordering=name|-created_at
```

---

## Running Tests
```bash
# All tests
python manage.py test

# Single app
python manage.py test apps.users
python manage.py test apps.transactions
python manage.py test apps.categories
python manage.py test apps.analytics

# With detailed output
python manage.py test --verbosity=2
```

---

## Assumptions & Design Decisions

### Role-Based Access Control
The assignment defines Viewer, Analyst, and Admin roles. In a typical
multi-user company system this would mean Viewers and Analysts are
read-only. However this is a personal finance tracker — restricting
a user from managing their own financial records defeats the purpose
of the application.

**Design chosen:**
- Viewer and Analyst manage their own records fully
- Role differences apply to analytics depth and admin capabilities
- Admin can view all users' records (read-only for others) and manage
  roles via the API and Django admin panel

This reflects how roles would realistically work in a personal finance
product while still demonstrating meaningful role-based permission logic.

### Category Deletion
When a category is deleted, its transactions are kept with category
set to null (SET_NULL). Financial history should never be destroyed
by an admin action like deleting a category.

### Money Storage
DecimalField is used for all amounts. FloatField was deliberately
avoided due to floating point rounding errors which are unacceptable
in financial data.

### Separate Read/Write Serializers
All models use separate serializers for read and write operations.
This keeps validation logic clean and prevents computed fields
(like transaction_count) from interfering with input validation.

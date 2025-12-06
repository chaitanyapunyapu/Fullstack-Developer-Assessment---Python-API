## Restaurant Orders API – Django REST Framework

This project implements the **Fullstack Developer Assessment – Python API** using **Django REST Framework (DRF)**.

It models a small restaurant POS system with **menus, categories, items, orders, order items, and payments** and exposes an API to **list all orders with full item and payment details**.

### 1. Tech stack

- **Python**
- **Django 5** as the web framework
- **Django REST Framework (DRF)** for the API layer
- **SQLite** as the sample database (`db.sqlite3`)

### 2. Installation

From the project root (e.g. `D:\data`):

```bash
pip install -r requirements.txt
```

### 3. Database setup and seeding

**Step 1**: Create migration files from the models:

```bash
python manage.py makemigrations
```

**Step 2**: Apply migrations to create database tables:

```bash
python manage.py migrate
```

**Step 3**: Seed the database with sample data from CSV files (menus, categories, items, orders, payments):

```bash
python manage.py seed_sample_data
```

This command reads data from CSV files located in `orders/management/commands/`:
- `menu_items.csv` - Menu items data
- `orders_history.csv` - Order line items (53 rows)
- `payments.csv` - Payment records (17 rows)

You can run the seed command multiple times; it will skip if data already exists.

### 4. Running the API server

```bash
python manage.py runserver
```

By default, the API will run at `http://127.0.0.1:8000/`.

### 5. API endpoints (DRF)

Base path for this assessment:

- `api/orders/` – **GET**
  Returns all orders with:
  - `id`, `order_date`, `status`
  - `items[]`: each line item with `id`, `size`, `price`, `quantity`, `line_total` and nested `item` object (`id`, `name`, `category`, `menu`)
  - `payments[]`: payment records with `payment_id`, `payment_date`, `amount_due`, `tips`, `discount`, `total_paid`, `payment_type`, `payment_status`
  - Computed fields:
    - `order_total` – sum of `line_total` for that order (from **Orders History**)
    - `total_paid` – sum of `total_paid` across payments
    - `balance_due` – `order_total - total_paid`

- `api/orders/{id}/` – **GET**
  Returns a single order in the same structure.

The viewset is read-only (`ReadOnlyModelViewSet`) and uses `prefetch_related` to keep queries efficient when loading nested relations.

**API Documentation**:
- Interactive API documentation is available at `http://127.0.0.1:8000/api/` (DRF browsable API)
- All endpoints support JSON responses

### 6. How prices are handled

- **Source of truth for money**:
  - The `OrderItem` model stores `price`, `quantity`, and `line_total`, mirroring the **Orders History** sheet.
  - All financial calculations (`order_total`, `balance_due`) are based on these stored values.
- **Menu table usage**:
  - `Menu`, `Category`, and `Item` mirror the Menu sheet and are mainly used to add **descriptive context** (item name, category, menu name) to each line item.
  - `Item.size_desc` and `Item.price_desc` keep the original CSV text (e.g. `"Small, Large"` / `"1.50, 2.50"`), but we **do not recompute price** from this – we rely on Orders History.
- This matches how a real POS works: when an order is placed, the active menu & discounts are resolved to a final price and stored; analytics later read that stored value.

### 7. Testing in Postman

1. Start the server:
   ```bash
   python manage.py runserver
   ```
2. Open Postman and create a **GET** request to:
   - `http://127.0.0.1:8000/api/orders/`
3. You should see JSON with orders, nested line items (including item name/category/menu), and nested payments plus computed totals.
4. Test a single order:
   - `GET http://127.0.0.1:8000/api/orders/10/`

### 8. Security, Performance & Documentation

**Security**:
- The API uses Django's built-in security features (CSRF protection, SQL injection prevention)
- For production, implement authentication (JWT tokens, API keys) and rate limiting
- Currently configured for development (`DEBUG=True`); set `DEBUG=False` and configure `ALLOWED_HOSTS` for production

**Performance**:
- Uses `prefetch_related()` to avoid N+1 query problems when loading nested relations
- Database queries are optimized to load all related data in minimal queries
- For larger datasets, consider adding pagination (`PageNumberPagination` or `LimitOffsetPagination`)

**Documentation**:
- Code includes docstrings and comments explaining key design decisions
- API endpoints are self-documenting via DRF's browsable API
- README provides complete setup and usage instructions
- Data model relationships are clearly defined in models with appropriate foreign keys


# BiteRush (Flask + SQLite)

## What this is
**BiteRush** is a full-stack food ordering web application built with:
- Flask (routes + templates)
- SQLite (foods, users, orders)
- Session-based cart

It includes:
- Home, Menu, About, Contact pages
- User signup/login/logout
- Add-to-cart + checkout (delivery address)
- Order placement + confirmation
- Admin panel to add/edit/delete food items

## Project Structure (MVC-like)
- `app/routes/` - Flask route handlers (views)
- `app/services/` - business logic (auth/cart/order)
- `app/models/` - SQLite query helpers
- `app/templates/` - Jinja templates
- `app/static/` - CSS + JS
- `app/seed_data.py` - seeds admin + 50+ foods

## Setup
1. Open PowerShell in this folder (`e:\\Food Web`).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Run
```bash
python app.py
```
Then open:
- `http://127.0.0.1:5000`

On startup, the app will:
- create `biterush.db` (if it doesn’t exist)
- seed foods (50+ veg and non-veg)
- seed the initial admin user (if missing)

## Admin Credentials (initial seed)
Use:
- Email: `keshavamurthib00@gmai.com`
- Password: `Keshav@123`

Security note: for real projects, don’t hardcode passwords. To override defaults, set env vars:
- `SEED_ADMIN_EMAIL`
- `SEED_ADMIN_PASSWORD`
- `SECRET_KEY`

## Important Routes
- Home: `/`
- Menu: `/menu`
- Signup/Login:
  - `/signup`
  - `/login`
- Cart: `/cart`
- Checkout page: `/orders/checkout`
- Place order: `POST /checkout`
- Order confirmation: `/orders/confirmation/<order_id>`
- Admin:
  - Admin login: `/admin/login`
  - Dashboard: `/admin`
  - Add food: `/admin/foods/new`
  - Edit food: `/admin/foods/<food_id>/edit`

## Notes
- Foods are managed in SQLite table `foods`.
- Cart lives in `session["cart"]`.
- Orders are stored in `orders` and `order_items`.


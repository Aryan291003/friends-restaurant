# Friends Restaurant Bar & Grill

Online ordering and restaurant management system built with Python and Django.

![Home](docs/screenshots/01-home.png)

## Features
**Customers:** full Indian menu with search, category and veg filters · cart · pickup, delivery or
dine-in checkout · order tracking · accounts and order history · mobile-friendly.

**Staff:** daily overview · live order board · menu manager with sold-out toggle · Django admin.

**Built in:** server-side pricing, CSRF protection, role permissions, alcohol restricted to dine-in
with an age confirmation, automated tests, GitHub Actions CI, Docker, AWS menu updates.

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
python manage.py migrate
python manage.py import_menu
python manage.py create_staff_role
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000 (staff dashboard: `/staff/`, admin: `/admin/`).

For a staff account: in `/admin/`, create a user, tick **Staff status** and add the
**Restaurant Staff** group.

## Docker
Set `SECRET_KEY` and `DB_PASSWORD` in `.env`, then:
```bash
docker compose up --build
docker compose exec web python manage.py import_menu
docker compose exec web python manage.py createsuperuser
```

## Tests
```bash
python manage.py test      # needs DEBUG=True or a SECRET_KEY set
```

## Structure
```
config/        settings and URLs
restaurant/    models, views, cart, menu import, templates, CSS, tests, menu data
aws/           SQL queries, S3 update script, IAM policy
docs/          AWS guide and screenshots
```

## Screenshots
| Menu | Checkout |
|---|---|
| ![Menu](docs/screenshots/02-menu.png) | ![Checkout](docs/screenshots/04-checkout.png) |

| Cart | Order tracking |
|---|---|
| ![Cart](docs/screenshots/03-cart.png) | ![Tracking](docs/screenshots/05-order-status.png) |

| Dashboard | Live orders |
|---|---|
| ![Dashboard](docs/screenshots/06-dashboard.png) | ![Orders](docs/screenshots/07-order-board.png) |

| Menu manager | Mobile |
|---|---|
| ![Manager](docs/screenshots/08-menu-manager.png) | ![Mobile](docs/screenshots/09-mobile.png) |

Screenshots use sample data.

## Before going live
- Add your address, phone, hours and real prices.
- Online card payment is **not** included (pay at counter or on delivery). Add Stripe or similar if needed.
- Confirm tax and alcohol rules with your local authority.
- Serve over HTTPS with `DEBUG=False` and a strong `SECRET_KEY`.
- Add login rate limiting and checkout spam protection.

## AWS
See [docs/AWS.md](docs/AWS.md).

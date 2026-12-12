# Walex Electronics Web Catalogue

Walex Electronics is a Django-based electronics catalogue for browsing products and managing a small retail inventory. It provides a responsive customer-facing storefront and a separate, staff-only administration area.

The application uses SQLite for local development, Django server-rendered templates, and Pillow for safe image processing. It does not require PHP, XAMPP, MySQL, Node.js, or a frontend build step.

## Features

### Customer catalogue

- Responsive home page with category and featured-product browsing
- Search by product name, brand, SKU, or model
- Category and brand filtering
- Minimum/maximum price filtering
- In-stock and out-of-stock filters
- Price and creation-date sorting
- Pagination for catalogue results
- Product detail pages with specifications, warranty, gallery, and availability
- Direct WhatsApp enquiry links for a configured store number
- Contact page with store address, opening hours, phone, email, and WhatsApp details
- Light, dark, and system theme modes
- Theme preference retained in browser local storage

### Administration

- Staff authentication with session-based login
- Rate limiting for repeated login attempts
- Dashboard with product, publication, draft, and low-stock totals
- Complete inventory list with publication-status filtering
- Create, edit, publish, draft, archive, and delete products
- Concurrency protection against stale product edits
- Category creation, editing, and deletion
- Store settings management
- Product image upload, validation, removal, ordering, and preview
- Draft and archived product preview for staff
- Protected category deletion when products still belong to the category

### Data and product management

Each product has:

- Name, SKU, category, brand, and model
- Description, specifications, and warranty
- Price and stock quantity
- Availability and publication status
- Revision number for optimistic concurrency control
- Creation and update timestamps
- One or more processed gallery images

Products can be in one of three states:

- **Draft** — private and not visible to customers
- **Published** — visible in the storefront
- **Archived** — private and retained in the database

There is no checkout, payment processing, cart, order management, or stock reservation. Enquiry links are intended to continue the conversation outside the catalogue.

## Technology stack

| Area | Technology |
| --- | --- |
| Backend | Django 5.2 |
| Database | SQLite |
| Image processing | Pillow |
| Templates | Django HTML templates |
| Frontend | HTML, CSS, and vanilla JavaScript |
| Development platform | Python on Windows or another supported local platform |

Python package requirements are defined in `requirements.txt`.

## Project structure

```text
walex_web_catalogue/
├── config/                    Django project settings and URL configuration
├── store/                     Catalogue application
│   ├── management/commands/   Demo seeding and login-limit maintenance
│   ├── migrations/            Database schema migrations
│   ├── forms.py               Product, category, and settings forms
│   ├── models.py              Catalogue data models
│   ├── views.py               Public and staff view logic
│   └── tests.py               Automated Django tests
├── templates/                 Server-rendered HTML templates
├── static/assets/             CSS, JavaScript, icons, and illustrations
├── media/                     Uploaded category and product images
├── db.sqlite3                 Local SQLite database
├── manage.py                  Django command-line entry point
├── SETUP_WINDOWS.bat          Windows environment setup helper
├── START_WINDOWS.bat          Windows development-server helper
├── requirements.txt           Python dependencies
└── .env.example               Reference production environment variables
```

## Data model

The main models are:

- `Category` — a unique category name and optional category image
- `Product` — catalogue details, price, quantity, status, and revision
- `ProductImage` — processed product gallery images and display order
- `StoreSettings` — business profile, contact details, address, and opening hours
- `LoginLimit` — temporary IP/username counters used to limit failed logins

Django migrations are stored in `store/migrations/`.

## Routes

### Public pages

| Route | Purpose |
| --- | --- |
| `/` | Store homepage |
| `/catalogue/` | Searchable and filterable product catalogue |
| `/product/<id>/` | Published product details |
| `/contact/` | Store contact information |
| `/media/<id>/` | Public or staff-authorised product image |
| `/category-image/<id>/` | Category image |

### Staff pages

| Route | Purpose |
| --- | --- |
| `/admin/login/` | Staff login |
| `/admin/` | Administration dashboard |
| `/admin/products/` | Inventory management |
| `/admin/products/new/` | Add a product |
| `/admin/products/<id>/` | Edit a product |
| `/admin/preview/<id>/` | Preview draft or published product |
| `/admin/settings/` | Store settings and category management |

The staff routes require an authenticated, active Django user with staff privileges.

## Windows quick start

1. Install Python 3.12 or newer and ensure `python` is available in Command Prompt or PowerShell.
2. Extract the project without running files directly from the ZIP archive.
3. Open the project folder and double-click `SETUP_WINDOWS.bat`.
4. Choose whether to load the clearly labelled demonstration catalogue.
5. Create an administrator username and password when prompted.
6. Double-click `START_WINDOWS.bat`.
7. Open `http://127.0.0.1:8000/`.

Use `http://127.0.0.1:8000/admin/login/` to open the staff login page.

Keep the terminal window open while the server is running. Press `Ctrl+C` to stop it.

## Manual setup

Create an isolated environment and run the migrations:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
```

Optionally load demonstration data:

```powershell
.venv\Scripts\python.exe manage.py seed_demo
```

Create a staff administrator:

```powershell
.venv\Scripts\python.exe manage.py createsuperuser
```

Start the development server:

```powershell
.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

On macOS or Linux, create the environment with `python3 -m venv .venv` and use `.venv/bin/python` for subsequent commands.

## Administration guide

### Store settings

Configure the business description, address, opening hours, phone, email, and WhatsApp number. WhatsApp numbers must contain international digits only. For a Nigerian number, omit the initial zero and prefix the number with `234`.

### Managing categories

Add and edit category names and images from the settings page. A category cannot be deleted while one or more products reference it; reassign those products first.

### Managing products

For each product, provide a unique SKU, category, brand, model, price, and quantity. Add specifications in `Label: Value` format, with one specification per line.

Use **Draft** while preparing an item, **Published** to expose it publicly, or **Archived** to retain it privately. Publishing, unpublishing, and archiving do not require a full product deletion.

Stock availability is calculated from the product's availability flag and quantity:

- `available=True` and quantity greater than zero: in stock
- Quantity equal to zero or `available=False`: out of stock

The product quantity is only displayed to staff. Customers see availability rather than the exact count.

### Managing images

- Supported formats: JPEG, PNG, and WebP
- Maximum size: 5 MB per image
- Maximum dimensions: 16 megapixels and 6000 pixels per side
- Maximum gallery size: eight images per product
- Uploaded images are decoded and re-encoded as JPEG

Existing images can be reordered or removed before saving the product. The lowest sort order appears first in the public gallery.

### Security behaviour

Staff areas require a staff account. Product and category writes are protected by Django CSRF middleware. Public product routes only return published items.

Draft and archived product images are only returned to staff, and public media responses use Django file handling rather than exposing the `media/` directory. Password authentication uses Django's password validators and login attempts are temporarily limited.

Responses include a custom content security policy, cache prevention, frame protection, and production security settings controlled by the Django configuration.

## Development

Run Django's system checks:

```powershell
.venv\Scripts\python.exe manage.py check
```

Run migrations after model changes:

```powershell
.venv\Scripts\python.exe manage.py makemigrations
.venv\Scripts\python.exe manage.py migrate
```

Run the test suite:

```powershell
.venv\Scripts\python.exe manage.py test
```

See `VERIFICATION.md` for the verification scope and known testing limitations.

## Maintenance commands

Delete expired Django login sessions:

```powershell
.venv\Scripts\python.exe manage.py clearsessions
```

Remove expired temporary login attempt counters:

```powershell
.venv\Scripts\python.exe manage.py prune_login_limits
```

Change an administrator password:

```powershell
.venv\Scripts\python.exe manage.py changepassword USERNAME
```

## Backup and restore

Back up these items while the server is stopped:

- `db.sqlite3`
- `media/`
- `.local-secret`

The database contains products, users, settings, categories, and login counters. The media directory contains uploaded images. The local secret is used to sign sessions and other Django data in development.

Never publish database backups or `.local-secret`.

To restore an existing installation, stop the server, replace `db.sqlite3` and `media/`, and restore `.local-secret` if required. Run migrations only if the restored database belongs to a different application version.

## Production deployment

The Django development server is not intended for public deployment.

1. Provision a Python/Django host with persistent writable storage.
2. Install dependencies in a virtual environment.
3. Set a strong `DJANGO_SECRET_KEY`.
4. Set `DJANGO_DEBUG=0`.
5. Set `DJANGO_ALLOWED_HOSTS` to the real comma-separated domains.
6. Run migrations and collect static files:

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py collectstatic --noinput
   ```

7. Run `config.wsgi:application` using a production WSGI server such as Gunicorn.
8. Terminate HTTPS at the host or reverse proxy and verify forwarded-header handling.
9. Serve files from `staticfiles/` at `/static/`.
10. Route `/media/<id>/` through Django rather than exposing the entire media directory.

Production environment variables are documented in `.env.example`. `.env.example` is a reference only: this project does not automatically load `.env` files.

Before launch:

```powershell
.venv\Scripts\python.exe manage.py check --deploy
```

Verify staff authentication, publication privacy, HTTPS redirects, image access, and contact details. Replace demonstration products and illustrations before accepting real enquiries.

SQLite is suitable for local use and a small single-instance deployment. A PostgreSQL database should be considered for heavier writes or multiple application instances, subject to migration and hosting review.

## Demonstration assets

The application can optionally load labelled demonstration products and illustrations. Demonstration content is not verified store inventory and must not be presented as real stock or pricing.

Asset origins and usage are documented in `ASSET_SOURCES.md`.

## Current limitations

- No payments or checkout
- No shopping cart or order records
- No automated stock reservations
- No real-time inventory integration
- No public customer accounts
- No customer-submitted enquiry database
- No hosting or live WhatsApp delivery included
- SQLite is not recommended for a heavily concurrent, multi-instance deployment

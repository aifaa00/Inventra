# Inventra – Smart Inventory Management System

Inventra is a web-based inventory management system built with Flask.
It helps users track stock, get low-stock alerts, and manage items by category.

## Features
- User registration and login (hashed passwords)
- Role-based access: User and Admin dashboards
- Add, edit, delete inventory items with auto-generated item codes
- Stock in/out with movement history
- Low-stock and out-of-stock alerts
- Search and category filtering
- Admin: manage users, categories, and view feedback
- Feedback form in the footer and contact page

## Tech Stack
- Frontend: HTML, CSS, JavaScript
- Backend: Python (Flask), Flask-SQLAlchemy
- Database: SQLite

## Installation
1. Clone the repo: `git clone https://github.com/YOUR-USERNAME/Inventra.git`
2. `cd Inventra`
3. Create a virtual environment: `python -m venv venv` and activate it
4. Install dependencies: `pip install -r requirements.txt`
5. Run: `python app.py`
6. Open http://127.0.0.1:5000

## How to Use
1. Register an account and log in.
2. Go to **Add Item** to create inventory entries.
3. Use **Stock** to search, filter, update quantities, or delete items.
4. The **Dashboard** shows totals and low-stock alerts.
5. Admin login: `admin@inventra.com` / `admin123`

## Color Theme
#2B7ADB, #72BCD2, #98FB98, #FFFFFF

## Project Structure
Inventra/
├── static/
│   ├── css/
│   │   └── style.css          # Custom styling and color theme
│   ├── img/                   # Logos, icons, and static graphics
│   └── js/
│       └── main.js            # Frontend interactivity
├── templates/
│   ├── base.html              # Base layout template (navbar, footer)
│   ├── categories.html        # Category management page
│   ├── contact.html           # Contact page
│   ├── dashboard_admin.html   # Admin dashboard
│   ├── dashboard_user.html    # User dashboard
│   ├── feedback.html          # Admin feedback view
│   ├── index.html             # Home / landing page
│   ├── login.html             # User login page
│   ├── product_form.html      # Add / edit inventory item form
│   ├── products.html          # Inventory list, search, and stock actions
│   ├── register.html          # User registration page
│   └── users.html             # Admin user management page
├── .gitignore                 # Files and folders ignored by Git
└── app.py                     # Main Flask application, routes, and models

## Author
Aifaa Ibrahim Rasheed - Girls to Code 2026 # Inventra

# 🎓 Alumni Management System

A comprehensive Django-based web application designed to bridge the gap between educational institutions and their alumni. This system features a custom admin dashboard, student lifecycle management, and automated promotion workflows.

## 🚀 Key Features

### 👨‍💼 Custom Admin Portal
- **Dashboard:** A fully custom administrative interface (`custom_admin`) built with **Bootstrap 5**, replacing the default Django admin.
- **Master Data Management:** Manage Organizations, Academic Years, Classes, and Sections.
- **Form Configurations:** Dynamic linking of years and classes to specific organizations.

### 🔄 Student Management
- **Student List:** View, search, and filter student records (`admin/student_list.html`).
- **Bulk Import:** Upload students via CSV with validation (`admin/import_students.html`).
- **Edit Records:** Update student details directly from the dashboard (`admin/student_edit.html`).
- **Promotion Workflow:** One-click "Move to Alumni" feature with custom exit reasons (`admin/move_confirm.html`).

### 📝 Registration & Public Facing
- **Student Registration:** Public form for new students (`student_register.html`).
- **Alumni Registration:** Form for alumni to self-register (`form_page.html`).
- **Dynamic Dropdowns:** HTMX/AJAX powered dropdowns for Organization → Year → Class logic (`dropdown_options.html`).

## 🛠️ Tech Stack

- **Backend:** Python 3.x, Django 5.x
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript
- **Database:** SQLite (default) / PostgreSQL (production ready)
- **API:** Django REST Framework (DRF) for dashboard data handling

## 📂 Project Structure

ALUMNI MANAGEMENT
├── alumni/                 # Project Settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── alumni_app/             # Main Application
│   ├── migrations/         # Database Migrations
│   ├── templates/          # HTML Frontend
│   │   ├── admin/          # Student Management Templates
│   │   │   ├── import_students.html
│   │   │   ├── move_confirm.html
│   │   │   ├── student_edit.html
│   │   │   └── student_list.html
│   │   │
│   │   ├── custom_admin/   # Admin Dashboard Templates
│   │   │   ├── dashboard.html
│   │   │   └── login.html
│   │   │
│   │   ├── base.html       # Base layout (Navbar/Sidebar)
│   │   ├── dropdown_options.html
│   │   ├── form_page.html  # Alumni Registration
│   │   ├── landing.html    # Home Page
│   │   └── student_register.html
│   │
│   ├── admin.py            # Default Django Admin config
│   ├── forms.py            # Django Forms (AlumniForm, StudentForm, CSVImport)
│   ├── models.py           # Database Models
│   ├── serializers.py      # API Serializers for Dashboard
│   ├── urls.py             # App-level URL routing
│   └── views.py            # Business Logic
│
├── db.sqlite3              # Database File
├── manage.py               # Django Command Utility
└── requirements.txt        # Python Dependencies


## 📂 Database details
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'alumni_db',       # Must match the name you created in DBeaver
        'USER': 'postgres',        # Your Postgres username
        'PASSWORD': 'root', 
        'HOST': 'localhost',
        'PORT': '5432',
        }
    }


## Admin login Details
    Username: manoj
    Password: 123456789  

## Installation and Setup
    1. Clone the repository
        git clone [https://github.com/manojfullstack/Alumni_Management.git]
        cd alumni

        Create Virtual Environment (Optional but Recommended)
        # Windows
            python -m venv venv
            venv\Scripts\activate

        # Mac/Linux
            python3 -m venv venv
            source venv/bin/activate

    2. Install Dependencies    
        pip install django djangorestframework

    3. Database Migration
        python manage.py makemigrations
        python manage.py migrate  
     
     4.Run the server
        python manage.py runserver
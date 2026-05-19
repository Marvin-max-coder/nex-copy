# Backend File Guide

This document explains the role of each file in the Python backend directory.

## `app.py`

-   **Purpose**: Main entry point of the Flask application.
-   **Key Functions**:
    -   Initializes and configures the Flask app.
    -   Registers all API blueprints (routes).
    -   Serves the static frontend files (`index.html`, `admin.html`, etc.).
    -   Defines global error handlers (e.g., for 404 and 500 errors).
    -   Starts the web server.
-   **How to Run**: `python app.py`

## `database.py`

-   **Purpose**: Handles all interactions with the SQLite database.
-   **Key Functions**:
    -   `init_db()`: Creates the database file and all tables if they don't exist. It also seeds an initial admin user.
    -   `get_db_connection()`: Establishes a connection to the `tms.sqlite` file.
    -   `run()`: Executes SQL commands that modify data (INSERT, UPDATE, DELETE).
    -   `get()`: Fetches a single record from the database.
    -   `all()`: Fetches a list of records from the database.

## `requirements.txt`

-   **Purpose**: Lists all the Python packages the backend depends on.
-   **Key Packages**:
    -   `Flask`: The web framework used.
    -   `python-dotenv`: For managing environment variables (like `JWT_SECRET`).
    -   `PyJWT` & `bcrypt`: For handling JWT-based authentication and password hashing.
    -   `requests` & `beautifulsoup4`: For web scraping in the crawler.
    -   `pytesseract` & `Pillow`: For Optical Character Recognition (OCR) from images.
-   **How to Use**: `pip install -r requirements.txt`

## `routes/`

This directory contains the API endpoints, organized by functionality.

### `routes/__init__.py`

-   **Purpose**: Marks the `routes` directory as a Python package.

### `routes/auth.py`

-   **Purpose**: Defines the `/auth/login` endpoint.
-   **Functionality**: Handles user login, verifies credentials, and issues a JWT token upon success.

### `routes/public.py`

-   **Purpose**: Defines all public-facing API endpoints that do not require authentication.
-   **Functionality**: Provides endpoints for fetching routes, schedules, and driver information, as well as the main search functionality.

### `routes/admin.py`

-   **Purpose**: Defines all administrative API endpoints, which require admin-level authentication.
-   **Functionality**: Provides full CRUD (Create, Read, Update, Delete) operations for buses, drivers, routes, and schedules.

### `routes/crawler.py`

-   **Purpose**: Defines endpoints for the web crawler and OCR functionality.
-   **Functionality**:
    -   `/admin/crawl/run`: Scrapes a given URL for schedule data and saves it to the database.
    -   `/admin/crawl/ocr`: Extracts text from an uploaded image file.

### `routes/auth_utils.py`

-   **Purpose**: Provides utility functions for authentication and authorization.
-   **Key Functions**:
    -   `hash_password()` & `verify_password()`: For password security.
    -   `create_token()`: Generates a JWT.
    -   `require_auth()`: A decorator to protect endpoints that require a valid token.
    -   `require_role()`: A decorator to restrict access to endpoints based on user role (e.g., 'admin').

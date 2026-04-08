# Cloud Finance Dashboard

A comprehensive personal finance web application built with Python Flask and PostgreSQL. 

This application provides a fully functional server-side rendered Web UI (using HTML and Jinja templates) integrated seamlessly with the backend Python app.

## 🚀 Architecture & Deployment

This application is designed specifically for cloud deployments and is architected to run on Microsoft Azure:

- **Azure Frontend (App Service):** The Python Flask application is deployed onto **Azure App Service (Azure Web App)**. It manages all backend business logic and serves the frontend web pages directly to the user.
- **Azure Backend (Database):** The data tier is securely hosted on **Azure Database for PostgreSQL** Flexible Server. 

## ✨ Features

- **User Authentication:** Secure user registration, login, and session management.
- **Financial Dashboard:** A comprehensive view of monthly incomes, total expenses, and net balance.
- **Income & Expense Tracking:** Add, categorise, and manage your daily transactions in real-time.
- **Budgeting:** Set and monitor monthly budgets across different financial categories.
- **RESTful APIs:** Includes a full suite of JSON `/api/` endpoints, allowing for external integration or headless usage.

## 🛠️ Tech Stack

- **Core:** Python 3, Flask framework
- **Database:** PostgreSQL (using the `psycopg2` driver)
- **Frontend UI:** HTML5, CSS3, rendered via Jinja2 templating
- **Cloud Infrastructure:** Microsoft Azure

## 💻 Local Development Setup

To run this application locally, follow these steps:

### 1. Prerequisites
- Python 3.8+ installed on your machine
- A PostgreSQL server running locally or accessible remotely (e.g., Azure PostgreSQL).

### 2. Installation
Ensure you are in the application root directory:
```bash
cd app
```

Create a virtual environment and install all dependencies:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows, use: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Environment Variables Configuration
Duplicate the `.env.example` file and rename it to `.env`:
```bash
cp .env.example .env
```
Update the `.env` file with your database credentials:
```env
FLASK_ENV=development
JWT_SECRET=your-secret-key

# Azure PostgreSQL Configuration (or local Database)
PGHOST=your-database-server.postgres.database.azure.com
PGPORT=5432
PGDATABASE=your-database-name
PGUSER=your-database-username
PGPASSWORD=your-database-password
PGSSLMODE=require
```

*(Note: The Flask application runs `init_db()` internally to automatically create all required database tables on startup).*

### 4. Running the Application
Start the Flask development server:
```bash
python app.py
```

The application's frontend pages will now be accessible at `http://127.0.0.1:8000`. Simply navigate there in your web browser.

---

### 5. Sample look
<img width="550" height="650" alt="Screenshot 2026-03-30 at 9 20 45 PM" src="https://github.com/user-attachments/assets/dbc395fa-6832-453d-9a34-5df6a6a31033" />
<img width="455" height="650" alt="Screenshot 2026-03-30 at 9 21 18 PM" src="https://github.com/user-attachments/assets/e162e840-4474-4de4-8bc2-62d72d474113" />



### *A Note on the `frontend/` directory*
*You may notice a `frontend/` folder in this repository. This contains an experimental React/Vite based user interface designed to interact exclusively with the JSON `/api/` routes. However, simply running `app.py` as described in step 4 will serve the complete, fully functional HTML-based frontend directly from the backend, without needing to run the React app separately.*

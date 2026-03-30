from datetime import date, datetime, timedelta
import os

import jwt
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, jsonify, request, redirect, render_template, url_for, session
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

app.config["JWT_SECRET"] = os.environ.get("JWT_SECRET", "dev-secret")
app.config["JWT_TTL_DAYS"] = int(os.environ.get("JWT_TTL_DAYS", "7"))

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(","
            )
        }
    },
)


def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get("PGHOST", "thilakdb.postgres.database.azure.com"),
        port=os.environ.get("PGPORT", "5432"),
        database=os.environ.get("PGDATABASE", "postgres"),
        user=os.environ.get("PGUSER", "thilak"),
        password=os.environ.get("PGPASSWORD", "Nithya181601"),
        sslmode=os.environ.get("PGSSLMODE", "require"),
    )


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS public.users (
            id SERIAL PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            name VARCHAR(120),
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS public.categories (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
            name VARCHAR(120) NOT NULL,
            kind VARCHAR(20) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (user_id, name, kind)
        );

        CREATE TABLE IF NOT EXISTS public.expenses (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
            category_id INTEGER REFERENCES public.categories(id) ON DELETE SET NULL,
            amount NUMERIC(12, 2) NOT NULL,
            note TEXT,
            spent_at DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS public.incomes (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
            category_id INTEGER REFERENCES public.categories(id) ON DELETE SET NULL,
            amount NUMERIC(12, 2) NOT NULL,
            note TEXT,
            received_at DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS public.budgets (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
            category_id INTEGER NOT NULL REFERENCES public.categories(id) ON DELETE CASCADE,
            month INTEGER NOT NULL,
            year INTEGER NOT NULL,
            amount NUMERIC(12, 2) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (user_id, category_id, month, year)
        );

        CREATE INDEX IF NOT EXISTS idx_expenses_user_date
            ON public.expenses(user_id, spent_at);
        CREATE INDEX IF NOT EXISTS idx_incomes_user_date
            ON public.incomes(user_id, received_at);
        """
    )
    conn.commit()
    cur.close()
    conn.close()


def fetch_all(query, params=()):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(query, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def fetch_one(query, params=()):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(query, params)
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def execute(query, params=(), returning=False):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute(query, params)
    row = cur.fetchone() if returning else None
    conn.commit()
    cur.close()
    conn.close()
    return row


def create_token(user_id):
    payload = {
        "sub": str(user_id),
        "exp": datetime.utcnow() + timedelta(days=app.config["JWT_TTL_DAYS"]),
    }
    return jwt.encode(payload, app.config["JWT_SECRET"], algorithm="HS256")


def get_auth_user_id():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None, (jsonify({"error": "Missing or invalid token"}), 401)
    token = auth_header.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, app.config["JWT_SECRET"], algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None, (jsonify({"error": "Token expired"}), 401)
    except jwt.InvalidTokenError:
        return None, (jsonify({"error": "Invalid token"}), 401)
    return int(payload["sub"]), None


@app.route("/", methods=["GET"])
def index():
    """Home page - redirects to login"""
    return redirect(url_for("login_page"))


@app.route("/login", methods=["GET", "POST"])
def login_page():
    """Login page"""
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        
        if not username or not password:
            return render_template("login.html", 
                                 message="Username and password are required", 
                                 message_type="error")
        
        try:
            # Treat username as email for login
            user = fetch_one(
                "SELECT id, email, name, password_hash FROM public.users WHERE email=%s",
                (username,),
            )
            
            if not user:
                return render_template("login.html", 
                                     message=f"User '{username}' not found. Please register first or visit /create-test-user to create a test account.", 
                                     message_type="error")
            
            if not check_password_hash(user["password_hash"], password):
                return render_template("login.html", 
                                     message="Invalid password. Please try again.", 
                                     message_type="error")
            
            session["user_id"] = user["id"]
            session["user_email"] = user["email"]
            session["user_name"] = user["name"]
            return redirect(url_for("dashboard_page"))
        except Exception as e:
            return render_template("login.html", 
                                 message=f"Database error: {str(e)}", 
                                 message_type="error")
    
    message = request.args.get("message")
    message_type = request.args.get("message_type", "info")
    return render_template("login.html", message=message, message_type=message_type)


@app.route("/register", methods=["GET", "POST"])
def register_page():
    """Register page"""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        
        if not email or not password:
            return render_template("register.html", 
                                 message="Email and password are required", 
                                 message_type="error")
        
        if password != confirm_password:
            return render_template("register.html", 
                                 message="Passwords do not match", 
                                 message_type="error")
        
        if len(password) < 6:
            return render_template("register.html", 
                                 message="Password must be at least 6 characters", 
                                 message_type="error")
        
        existing = fetch_one("SELECT id FROM public.users WHERE email=%s", (email,))
        if existing:
            return render_template("register.html", 
                                 message="Email already registered", 
                                 message_type="error")
        
        password_hash = generate_password_hash(password)
        # Use username as name if provided, otherwise use email
        name = username if username else email.split("@")[0]
        
        user = execute(
            """
            INSERT INTO public.users (email, name, password_hash)
            VALUES (%s, %s, %s)
            RETURNING id, email, name
            """,
            (email, name, password_hash),
            returning=True,
        )
        
        if user:
            return render_template("success.html", 
                                 message="Registration successful! You can now login.",
                                 user=user)
    
    message = request.args.get("message")
    message_type = request.args.get("message_type", "info")
    return render_template("register.html", message=message, message_type=message_type)


@app.route("/dashboard", methods=["GET"])
def dashboard_page():
    """Finance Dashboard - main page after login"""
    if "user_id" not in session:
        return redirect(url_for("login_page", message="Please login first", message_type="error"))
    
    user_id = session["user_id"]
    
    # Get summary data
    today = date.today()
    month = int(request.args.get("month", today.month))
    year = int(request.args.get("year", today.year))
    
    try:
        totals = fetch_one(
            """
            SELECT
                COALESCE(SUM(e.amount), 0) AS total_expense,
                (
                    SELECT COALESCE(SUM(i.amount), 0)
                    FROM public.incomes i
                    WHERE i.user_id=%s AND EXTRACT(MONTH FROM i.received_at)=%s AND EXTRACT(YEAR FROM i.received_at)=%s
                ) AS total_income
            FROM public.expenses e
            WHERE e.user_id=%s AND EXTRACT(MONTH FROM e.spent_at)=%s AND EXTRACT(YEAR FROM e.spent_at)=%s
            """,
            (user_id, month, year, user_id, month, year),
        )
        
        recent_expenses = fetch_all(
            """
            SELECT e.id, e.amount, e.note, e.spent_at, c.name AS category_name
            FROM public.expenses e
            LEFT JOIN public.categories c ON e.category_id = c.id
            WHERE e.user_id=%s
            ORDER BY e.spent_at DESC
            LIMIT 5
            """,
            (user_id,),
        )
        
        recent_incomes = fetch_all(
            """
            SELECT i.id, i.amount, i.note, i.received_at, c.name AS category_name
            FROM public.incomes i
            LEFT JOIN public.categories c ON i.category_id = c.id
            WHERE i.user_id=%s
            ORDER BY i.received_at DESC
            LIMIT 5
            """,
            (user_id,),
        )
        
        total_expense = float(totals.get("total_expense", 0) or 0)
        total_income = float(totals.get("total_income", 0) or 0)
        net = total_income - total_expense
        
    except Exception as e:
        total_expense = 0
        total_income = 0
        net = 0
        recent_expenses = []
        recent_incomes = []
    
    return render_template("dashboard.html", 
                         total_expense=total_expense,
                         total_income=total_income,
                         net=net,
                         recent_expenses=recent_expenses,
                         recent_incomes=recent_incomes,
                         month=month,
                         year=year,
                         user_name=session.get("user_name", "User"))


@app.route("/users", methods=["GET"])
def users_page():
    """Users page - shows all users (requires login)"""
    if "user_id" not in session:
        return redirect(url_for("login_page", message="Please login first", message_type="error"))
    
    users = fetch_all("SELECT id, email, name, created_at FROM public.users ORDER BY created_at DESC")
    
    message = request.args.get("message")
    message_type = request.args.get("message_type", "info")
    return render_template("users.html", users=users, message=message, message_type=message_type)


@app.route("/expenses", methods=["GET"])
def expenses_page():
    """Expenses management page"""
    if "user_id" not in session:
        return redirect(url_for("login_page", message="Please login first", message_type="error"))
    
    user_id = session["user_id"]
    
    try:
        expenses = fetch_all(
            """
            SELECT e.id, e.amount, e.note, e.spent_at, c.name AS category_name
            FROM public.expenses e
            LEFT JOIN public.categories c ON e.category_id = c.id
            WHERE e.user_id=%s
            ORDER BY e.spent_at DESC
            """,
            (user_id,),
        )
        
        categories = fetch_all(
            "SELECT id, name FROM public.categories WHERE user_id=%s AND kind='expense' ORDER BY name",
            (user_id,),
        )
    except Exception as e:
        expenses = []
        categories = []
    
    return render_template("expenses.html", expenses=expenses, categories=categories, today=date.today().isoformat())


@app.route("/expenses/add", methods=["POST"])
def add_expense():
    """Add new expense"""
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    
    user_id = session["user_id"]
    amount = float(request.form.get("amount", 0))
    category_id = request.form.get("category_id") or None
    note = request.form.get("note", "").strip()
    spent_at = request.form.get("spent_at") or date.today().isoformat()
    
    try:
        execute(
            "INSERT INTO public.expenses (user_id, category_id, amount, note, spent_at) VALUES (%s, %s, %s, %s, %s)",
            (user_id, category_id, amount, note, spent_at),
        )
    except Exception as e:
        pass
    
    return redirect(url_for("expenses_page"))


@app.route("/expenses/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    """Delete expense"""
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    
    user_id = session["user_id"]
    
    try:
        execute(
            "DELETE FROM public.expenses WHERE id=%s AND user_id=%s",
            (expense_id, user_id),
        )
    except Exception:
        pass
    
    return redirect(url_for("expenses_page"))


@app.route("/categories/add", methods=["POST"])
def add_category():
    """Add new category"""
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    
    user_id = session["user_id"]
    name = request.form.get("name", "").strip()
    kind = request.form.get("kind", "expense")
    
    try:
        execute(
            "INSERT INTO public.categories (user_id, name, kind) VALUES (%s, %s, %s)",
            (user_id, name, kind),
        )
    except Exception:
        pass
    
    if kind == "expense":
        return redirect(url_for("expenses_page"))
    elif kind == "income":
        return redirect(url_for("incomes_page"))
    else:
        return redirect(url_for("dashboard_page"))


@app.route("/incomes", methods=["GET"])
def incomes_page():
    """Incomes management page"""
    if "user_id" not in session:
        return redirect(url_for("login_page", message="Please login first", message_type="error"))
    
    user_id = session["user_id"]
    
    try:
        incomes = fetch_all(
            """
            SELECT i.id, i.amount, i.note, i.received_at, c.name AS category_name
            FROM public.incomes i
            LEFT JOIN public.categories c ON i.category_id = c.id
            WHERE i.user_id=%s
            ORDER BY i.received_at DESC
            """,
            (user_id,),
        )
        
        categories = fetch_all(
            "SELECT id, name FROM public.categories WHERE user_id=%s AND kind='income' ORDER BY name",
            (user_id,),
        )
    except Exception:
        incomes = []
        categories = []
    
    return render_template("expenses.html", expenses=incomes, categories=categories, today=date.today().isoformat(), is_income=True)


@app.route("/incomes/delete/<int:income_id>", methods=["POST"])
def delete_income(income_id):
    """Delete income"""
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    
    user_id = session["user_id"]
    
    try:
        execute(
            "DELETE FROM public.incomes WHERE id=%s AND user_id=%s",
            (income_id, user_id),
        )
    except Exception:
        pass
    
    return redirect(url_for("incomes_page"))


@app.route("/incomes/add", methods=["POST"])
def add_income():
    """Add new income"""
    if "user_id" not in session:
        return redirect(url_for("login_page"))
    
    user_id = session["user_id"]
    amount = float(request.form.get("amount", 0))
    category_id = request.form.get("category_id") or None
    note = request.form.get("note", "").strip()
    received_at = request.form.get("received_at") or date.today().isoformat()
    
    try:
        execute(
            "INSERT INTO public.incomes (user_id, category_id, amount, note, received_at) VALUES (%s, %s, %s, %s, %s)",
            (user_id, category_id, amount, note, received_at),
        )
    except Exception:
        pass
    
    return redirect(url_for("incomes_page"))


@app.route("/budgets", methods=["GET"])
def budgets_page():
    """Budgets management page"""
    if "user_id" not in session:
        return redirect(url_for("login_page", message="Please login first", message_type="error"))
    
    return render_template("expenses.html", expenses=[], categories=[], today=date.today().isoformat(), is_budget=True)


@app.route("/logout", methods=["GET"])
def logout():
    """Logout and clear session"""
    session.clear()
    return redirect(url_for("login_page", message="Logged out successfully", message_type="success"))


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    name = (data.get("name") or "").strip()

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    existing = fetch_one("SELECT id FROM public.users WHERE email=%s", (email,))
    if existing:
        return jsonify({"error": "Email already registered"}), 409

    password_hash = generate_password_hash(password)
    user = execute(
        """
        INSERT INTO public.users (email, name, password_hash)
        VALUES (%s, %s, %s)
        RETURNING id, email, name, created_at
        """,
        (email, name, password_hash),
        returning=True,
    )
    token = create_token(user["id"])
    return jsonify({"token": token, "user": user}), 201


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = fetch_one(
        "SELECT id, email, name, password_hash FROM public.users WHERE email=%s",
        (email,),
    )
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password"}), 401

    token = create_token(user["id"])
    return jsonify(
        {
            "token": token,
            "user": {"id": user["id"], "email": user["email"], "name": user["name"]},
        }
    )


@app.route("/api/me", methods=["GET"])
def me():
    user_id, error = get_auth_user_id()
    if error:
        return error
    user = fetch_one(
        "SELECT id, email, name, created_at FROM public.users WHERE id=%s",
        (user_id,),
    )
    return jsonify(user)


@app.route("/api/categories", methods=["GET", "POST"])
def categories():
    user_id, error = get_auth_user_id()
    if error:
        return error

    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        name = (data.get("name") or "").strip()
        kind = (data.get("kind") or "expense").strip().lower()
        if not name or kind not in {"expense", "income"}:
            return jsonify({"error": "Invalid category"}), 400

        try:
            category = execute(
                """
                INSERT INTO public.categories (user_id, name, kind)
                VALUES (%s, %s, %s)
                RETURNING id, name, kind
                """,
                (user_id, name, kind),
                returning=True,
            )
        except psycopg2.Error:
            return jsonify({"error": "Category already exists"}), 409

        return jsonify(category), 201

    kind_filter = request.args.get("kind")
    if kind_filter:
        rows = fetch_all(
            "SELECT id, name, kind FROM public.categories WHERE user_id=%s AND kind=%s ORDER BY name",
            (user_id, kind_filter),
        )
    else:
        rows = fetch_all(
            "SELECT id, name, kind FROM public.categories WHERE user_id=%s ORDER BY kind, name",
            (user_id,),
        )
    return jsonify(rows)


@app.route("/api/expenses", methods=["GET", "POST"])
def expenses():
    user_id, error = get_auth_user_id()
    if error:
        return error

    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        amount = data.get("amount")
        category_id = data.get("category_id")
        note = (data.get("note") or "").strip()
        spent_at = data.get("spent_at") or date.today().isoformat()

        if amount is None:
            return jsonify({"error": "Amount is required"}), 400

        expense = execute(
            """
            INSERT INTO public.expenses (user_id, category_id, amount, note, spent_at)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, category_id, amount, note, spent_at, created_at
            """,
            (user_id, category_id, amount, note, spent_at),
            returning=True,
        )
        return jsonify(expense), 201

    start = request.args.get("start")
    end = request.args.get("end")
    if start and end:
        rows = fetch_all(
            """
            SELECT e.id, e.amount, e.note, e.spent_at, e.category_id, c.name AS category_name
            FROM public.expenses e
            LEFT JOIN public.categories c ON e.category_id = c.id
            WHERE e.user_id=%s AND e.spent_at BETWEEN %s AND %s
            ORDER BY e.spent_at DESC
            """,
            (user_id, start, end),
        )
    else:
        rows = fetch_all(
            """
            SELECT e.id, e.amount, e.note, e.spent_at, e.category_id, c.name AS category_name
            FROM public.expenses e
            LEFT JOIN public.categories c ON e.category_id = c.id
            WHERE e.user_id=%s
            ORDER BY e.spent_at DESC
            """,
            (user_id,),
        )
    return jsonify(rows)


@app.route("/api/expenses/<int:expense_id>", methods=["PUT", "DELETE"])
def expense_detail(expense_id):
    user_id, error = get_auth_user_id()
    if error:
        return error

    if request.method == "DELETE":
        execute(
            "DELETE FROM public.expenses WHERE id=%s AND user_id=%s",
            (expense_id, user_id),
        )
        return jsonify({"status": "deleted"})

    data = request.get_json(silent=True) or {}
    amount = data.get("amount")
    category_id = data.get("category_id")
    note = (data.get("note") or "").strip()
    spent_at = data.get("spent_at")

    updated = execute(
        """
        UPDATE public.expenses
        SET amount=%s, category_id=%s, note=%s, spent_at=%s
        WHERE id=%s AND user_id=%s
        RETURNING id, category_id, amount, note, spent_at
        """,
        (amount, category_id, note, spent_at, expense_id, user_id),
        returning=True,
    )
    if not updated:
        return jsonify({"error": "Expense not found"}), 404
    return jsonify(updated)


@app.route("/api/incomes", methods=["GET", "POST"])
def incomes():
    user_id, error = get_auth_user_id()
    if error:
        return error

    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        amount = data.get("amount")
        category_id = data.get("category_id")
        note = (data.get("note") or "").strip()
        received_at = data.get("received_at") or date.today().isoformat()

        if amount is None:
            return jsonify({"error": "Amount is required"}), 400

        income = execute(
            """
            INSERT INTO public.incomes (user_id, category_id, amount, note, received_at)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, category_id, amount, note, received_at, created_at
            """,
            (user_id, category_id, amount, note, received_at),
            returning=True,
        )
        return jsonify(income), 201

    start = request.args.get("start")
    end = request.args.get("end")
    if start and end:
        rows = fetch_all(
            """
            SELECT i.id, i.amount, i.note, i.received_at, i.category_id, c.name AS category_name
            FROM public.incomes i
            LEFT JOIN public.categories c ON i.category_id = c.id
            WHERE i.user_id=%s AND i.received_at BETWEEN %s AND %s
            ORDER BY i.received_at DESC
            """,
            (user_id, start, end),
        )
    else:
        rows = fetch_all(
            """
            SELECT i.id, i.amount, i.note, i.received_at, i.category_id, c.name AS category_name
            FROM public.incomes i
            LEFT JOIN public.categories c ON i.category_id = c.id
            WHERE i.user_id=%s
            ORDER BY i.received_at DESC
            """,
            (user_id,),
        )
    return jsonify(rows)


@app.route("/api/incomes/<int:income_id>", methods=["PUT", "DELETE"])
def income_detail(income_id):
    user_id, error = get_auth_user_id()
    if error:
        return error

    if request.method == "DELETE":
        execute(
            "DELETE FROM public.incomes WHERE id=%s AND user_id=%s",
            (income_id, user_id),
        )
        return jsonify({"status": "deleted"})

    data = request.get_json(silent=True) or {}
    amount = data.get("amount")
    category_id = data.get("category_id")
    note = (data.get("note") or "").strip()
    received_at = data.get("received_at")

    updated = execute(
        """
        UPDATE public.incomes
        SET amount=%s, category_id=%s, note=%s, received_at=%s
        WHERE id=%s AND user_id=%s
        RETURNING id, category_id, amount, note, received_at
        """,
        (amount, category_id, note, received_at, income_id, user_id),
        returning=True,
    )
    if not updated:
        return jsonify({"error": "Income not found"}), 404
    return jsonify(updated)


@app.route("/api/budgets", methods=["GET", "POST"])
def budgets():
    user_id, error = get_auth_user_id()
    if error:
        return error

    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        category_id = data.get("category_id")
        month = data.get("month")
        year = data.get("year")
        amount = data.get("amount")

        if not category_id or not month or not year or amount is None:
            return jsonify({"error": "Category, month, year, and amount are required"}), 400

        budget = execute(
            """
            INSERT INTO public.budgets (user_id, category_id, month, year, amount)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (user_id, category_id, month, year)
            DO UPDATE SET amount = EXCLUDED.amount
            RETURNING id, category_id, month, year, amount
            """,
            (user_id, category_id, month, year, amount),
            returning=True,
        )
        return jsonify(budget), 201

    month = request.args.get("month")
    year = request.args.get("year")
    if month and year:
        rows = fetch_all(
            """
            SELECT b.id, b.category_id, b.month, b.year, b.amount, c.name AS category_name
            FROM public.budgets b
            JOIN public.categories c ON b.category_id = c.id
            WHERE b.user_id=%s AND b.month=%s AND b.year=%s
            ORDER BY c.name
            """,
            (user_id, month, year),
        )
    else:
        rows = fetch_all(
            """
            SELECT b.id, b.category_id, b.month, b.year, b.amount, c.name AS category_name
            FROM public.budgets b
            JOIN public.categories c ON b.category_id = c.id
            WHERE b.user_id=%s
            ORDER BY b.year DESC, b.month DESC
            """,
            (user_id,),
        )
    return jsonify(rows)


@app.route("/api/budgets/<int:budget_id>", methods=["DELETE"])
def budget_delete(budget_id):
    user_id, error = get_auth_user_id()
    if error:
        return error
    execute(
        "DELETE FROM public.budgets WHERE id=%s AND user_id=%s",
        (budget_id, user_id),
    )
    return jsonify({"status": "deleted"})


@app.route("/api/reports/summary", methods=["GET"])
def report_summary():
    user_id, error = get_auth_user_id()
    if error:
        return error

    today = date.today()
    month = int(request.args.get("month", today.month))
    year = int(request.args.get("year", today.year))

    totals = fetch_one(
        """
        SELECT
            COALESCE(SUM(e.amount), 0) AS total_expense,
            (
                SELECT COALESCE(SUM(i.amount), 0)
                FROM public.incomes i
                WHERE i.user_id=%s AND EXTRACT(MONTH FROM i.received_at)=%s AND EXTRACT(YEAR FROM i.received_at)=%s
            ) AS total_income
        FROM public.expenses e
        WHERE e.user_id=%s AND EXTRACT(MONTH FROM e.spent_at)=%s AND EXTRACT(YEAR FROM e.spent_at)=%s
        """,
        (user_id, month, year, user_id, month, year),
    )

    by_category = fetch_all(
        """
        SELECT c.name AS category, COALESCE(SUM(e.amount), 0) AS total
        FROM public.categories c
        LEFT JOIN public.expenses e
            ON e.category_id = c.id
            AND e.user_id = c.user_id
            AND EXTRACT(MONTH FROM e.spent_at)=%s
            AND EXTRACT(YEAR FROM e.spent_at)=%s
        WHERE c.user_id=%s AND c.kind='expense'
        GROUP BY c.name
        ORDER BY total DESC
        """,
        (month, year, user_id),
    )

    budget_vs_actual = fetch_all(
        """
        SELECT c.name AS category,
               b.amount AS budget,
               COALESCE(SUM(e.amount), 0) AS actual
        FROM public.budgets b
        JOIN public.categories c ON b.category_id = c.id
        LEFT JOIN public.expenses e
            ON e.category_id = c.id
            AND e.user_id = b.user_id
            AND EXTRACT(MONTH FROM e.spent_at)=%s
            AND EXTRACT(YEAR FROM e.spent_at)=%s
        WHERE b.user_id=%s AND b.month=%s AND b.year=%s
        GROUP BY c.name, b.amount
        ORDER BY c.name
        """,
        (month, year, user_id, month, year),
    )

    return jsonify(
        {
            "month": month,
            "year": year,
            "totals": totals,
            "by_category": by_category,
            "budget_vs_actual": budget_vs_actual,
        }
    )


init_db()


@app.route("/create-test-user", methods=["GET"])
def create_test_user_route():
    """Temporary route to create a test user - REMOVE IN PRODUCTION"""
    try:
        test_email = "admin@test.com"
        test_password = "admin123"
        test_name = "Admin User"
        
        # Check if user exists
        existing = fetch_one("SELECT id, email, name FROM public.users WHERE email=%s", (test_email,))
        
        if existing:
            html = f"""
            <html>
            <head><title>Test User</title>
            <style>
                body {{ font-family: Arial; padding: 40px; background: #0a0e27; color: #00ffff; }}
                .container {{ max-width: 600px; margin: 0 auto; background: rgba(15, 23, 42, 0.8); padding: 30px; border: 1px solid #00ffff; }}
                h2 {{ color: #00ffff; }}
                a {{ color: #00ffff; text-decoration: none; border: 1px solid #00ffff; padding: 10px 20px; display: inline-block; margin-top: 20px; }}
                a:hover {{ background: rgba(0, 255, 255, 0.1); }}
            </style>
            </head>
            <body>
            <div class="container">
            <h2>✅ Test User Already Exists!</h2>
            <p><strong>Username/Email:</strong> {existing['email']}</p>
            <p><strong>Password:</strong> {test_password}</p>
            <p><strong>Name:</strong> {existing['name']}</p>
            <p><strong>User ID:</strong> {existing['id']}</p>
            <a href="/login">Go to Login</a>
            </div>
            </body>
            </html>
            """
            return html
        
        # Create user
        password_hash = generate_password_hash(test_password)
        user = execute(
            "INSERT INTO public.users (email, name, password_hash) VALUES (%s, %s, %s) RETURNING id, email, name",
            (test_email, test_name, password_hash),
            returning=True,
        )
        
        if user:
            html = f"""
            <html>
            <head><title>Test User Created</title>
            <style>
                body {{ font-family: Arial; padding: 40px; background: #0a0e27; color: #00ffff; }}
                .container {{ max-width: 600px; margin: 0 auto; background: rgba(15, 23, 42, 0.8); padding: 30px; border: 1px solid #00ffff; }}
                h2 {{ color: #00ffff; }}
                a {{ color: #00ffff; text-decoration: none; border: 1px solid #00ffff; padding: 10px 20px; display: inline-block; margin-top: 20px; }}
                a:hover {{ background: rgba(0, 255, 255, 0.1); }}
            </style>
            </head>
            <body>
            <div class="container">
            <h2>✅ Test User Created Successfully!</h2>
            <p><strong>Username/Email:</strong> {user['email']}</p>
            <p><strong>Password:</strong> {test_password}</p>
            <p><strong>Name:</strong> {user['name']}</p>
            <p><strong>User ID:</strong> {user['id']}</p>
            <p><strong>Database:</strong> thilakdb.postgres.database.azure.com</p>
            <a href="/login">Go to Login</a>
            </div>
            </body>
            </html>
            """
            return html
        else:
            return "<h2>Error: Failed to create user</h2>"
    except Exception as e:
        return f"<h2>Error: {str(e)}</h2><p>Check database connection settings.</p>"


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False, port=8000)

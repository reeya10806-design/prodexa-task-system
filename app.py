# ================================================================
#  app.py — Prodexa (FINAL STABLE VERSION)
# ================================================================

from flask import Flask, render_template, request, redirect, session, flash
from datetime import date, timedelta
import sqlite3

app = Flask(__name__)
app.secret_key = "prodexa_secret"

DATABASE = "database.db"


# ================================================================
# DATABASE
# ================================================================

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            email TEXT,
            password TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            description TEXT,
            deadline TEXT,
            priority TEXT,
            project TEXT DEFAULT '',
            status TEXT DEFAULT 'Pending'
        )
    """)

    try:
        cursor.execute("ALTER TABLE tasks ADD COLUMN project TEXT DEFAULT ''")
    except:
        pass

    conn.commit()
    conn.close()


init_db()


# ================================================================
# SIDEBAR COUNTS
# ================================================================

def sidebar_counts():
    if "user_id" not in session:
        return dict(inbox_count=0, today_count=0, done_count=0)

    uid = session["user_id"]
    today_str = date.today().strftime("%Y-%m-%d")
    conn = get_db_connection()

    inbox = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id=? AND status='Pending'",
        (uid,)
    ).fetchone()[0]

    today = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id=? AND deadline=? AND status='Pending'",
        (uid, today_str)
    ).fetchone()[0]

    done = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id=? AND status='Completed'",
        (uid,)
    ).fetchone()[0]

    conn.close()
    return dict(inbox_count=inbox, today_count=today, done_count=done)


# ================================================================
# AUTH
# ================================================================

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            conn = get_db_connection()
            conn.execute(
                "INSERT INTO users (username,email,password) VALUES (?,?,?)",
                (request.form["username"], request.form["email"], request.form["password"])
            )
            conn.commit()
            conn.close()
            return redirect("/login")
        except:
            return render_template("register.html", error="Username already exists")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (request.form["username"], request.form["password"])
        ).fetchone()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect("/dashboard")

        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ================================================================
# DASHBOARD
# ================================================================

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    tasks = conn.execute(
        "SELECT * FROM tasks WHERE user_id=? ORDER BY deadline",
        (session["user_id"],)
    ).fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        tasks=tasks,
        page="inbox",
        now=date.today(),
        current_date=date.today().strftime("%Y-%m-%d"),
        **sidebar_counts()
    )


@app.route("/today")
def today():
    if "user_id" not in session:
        return redirect("/login")

    today_str = date.today().strftime("%Y-%m-%d")

    conn = get_db_connection()
    tasks = conn.execute(
        "SELECT * FROM tasks WHERE user_id=? AND deadline=?",
        (session["user_id"], today_str)
    ).fetchall()
    conn.close()

    return render_template("dashboard.html", tasks=tasks, page="today", **sidebar_counts())


# ================================================================
# UPCOMING
# ================================================================

@app.route("/upcoming")
def upcoming():
    if "user_id" not in session:
        return redirect("/login")

    today_obj = date.today()
    conn = get_db_connection()

    tasks = conn.execute(
        "SELECT * FROM tasks WHERE user_id=?",
        (session["user_id"],)
    ).fetchall()

    conn.close()

    days = [today_obj + timedelta(days=i) for i in range(30)]

    return render_template(
        "upcoming.html",
        tasks=tasks,
        days=days,
        page="upcoming",
        now=today_obj,
        **sidebar_counts()
    )


# ================================================================
# FILTERS
# ================================================================

@app.route("/filters")
def filters():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    tasks = conn.execute(
        "SELECT * FROM tasks WHERE user_id=?",
        (session["user_id"],)
    ).fetchall()
    conn.close()

    return render_template("filters.html", tasks=tasks, page="filters", **sidebar_counts())


# ================================================================
# COMPLETED
# ================================================================

@app.route("/completed")
def completed():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    tasks = conn.execute(
        "SELECT * FROM tasks WHERE user_id=? AND status='Completed'",
        (session["user_id"],)
    ).fetchall()
    conn.close()

    return render_template("dashboard.html", tasks=tasks, page="completed", **sidebar_counts())


# ================================================================
# REPORTING
# ================================================================

@app.route("/reporting")
def reporting():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    total = conn.execute("SELECT COUNT(*) FROM tasks WHERE user_id=?", (session["user_id"],)).fetchone()[0]
    done = conn.execute("SELECT COUNT(*) FROM tasks WHERE status='Completed' AND user_id=?", (session["user_id"],)).fetchone()[0]
    pending = conn.execute("SELECT COUNT(*) FROM tasks WHERE status='Pending' AND user_id=?", (session["user_id"],)).fetchone()[0]

    conn.close()

    return render_template(
        "reporting.html",
        total=total,
        done=done,
        pending=pending,
        page="reporting",
        **sidebar_counts()
    )


# ================================================================
# ADD TASK
# ================================================================

@app.route("/add_task", methods=["POST"])
def add_task():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO tasks (user_id,title,description,deadline,priority,project,status) VALUES (?,?,?,?,?,?,?)",
        (
            session["user_id"],
            request.form["title"],
            request.form["description"],
            request.form["deadline"],
            request.form["priority"],
            request.form["project"],
            "Pending"
        )
    )
    conn.commit()
    conn.close()

    return redirect("/dashboard")


# ================================================================
# EDIT TASK
# ================================================================

@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    if request.method == "POST":
        conn.execute(
            "UPDATE tasks SET title=?,description=?,deadline=?,priority=?,project=? WHERE id=? AND user_id=?",
            (
                request.form["title"],
                request.form["description"],
                request.form["deadline"],
                request.form["priority"],
                request.form["project"],
                task_id,
                session["user_id"]
            )
        )
        conn.commit()
        conn.close()
        return redirect("/dashboard")

    task = conn.execute(
        "SELECT * FROM tasks WHERE id=? AND user_id=?",
        (task_id, session["user_id"])
    ).fetchone()
    conn.close()

    return render_template("edit_task.html", task=task)


# ================================================================
# COMPLETE (FIXED)
# ================================================================

@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    task = conn.execute(
        "SELECT status FROM tasks WHERE id=? AND user_id=?",
        (task_id, session["user_id"])
    ).fetchone()

    if task:
        new_status = "Completed" if task["status"] == "Pending" else "Pending"
        conn.execute(
            "UPDATE tasks SET status=? WHERE id=? AND user_id=?",
            (new_status, task_id, session["user_id"])
        )
        conn.commit()

    conn.close()
    return redirect("/dashboard")


# ================================================================
# DELETE (FIXED)
# ================================================================

@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    conn.execute(
        "DELETE FROM tasks WHERE id=? AND user_id=?",
        (task_id, session["user_id"])
    )
    conn.commit()
    conn.close()

    return redirect("/dashboard")


# ================================================================
# RUN
# ================================================================

if __name__ == "__main__":
    app.run(debug=True)
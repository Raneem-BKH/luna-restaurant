from flask import Flask, render_template, request, redirect, url_for, flash, g
import sqlite3
from datetime import datetime
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path("database/restaurant.db")

def get_db():
    if "db" not in g:
        DB_PATH.parent.mkdir(exist_ok=True)
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            guests INTEGER NOT NULL,
            reservation_date TEXT NOT NULL,
            reservation_time TEXT NOT NULL,
            message TEXT,
            created_at TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            rating INTEGER NOT NULL,
            comments TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    db.commit()

@app.before_request
def before_request():
    init_db()

@app.route("/")
def home():
    return render_template("index.html", title="Home")

@app.route("/menu")
def menu():
    dishes = [
        {"name": "Truffle Pasta", "category": "Main", "price": 49, "desc": "Creamy pasta with mushrooms and parmesan."},
        {"name": "Classic Burger", "category": "Main", "price": 42, "desc": "Beef patty, cheddar, lettuce, tomato, and house sauce."},
        {"name": "Grilled Chicken", "category": "Main", "price": 45, "desc": "Served with roasted vegetables and herb sauce."},
        {"name": "Caesar Salad", "category": "Starter", "price": 29, "desc": "Fresh lettuce, croutons, parmesan, and Caesar dressing."},
        {"name": "Molten Cake", "category": "Dessert", "price": 26, "desc": "Warm chocolate cake with vanilla ice cream."},
        {"name": "Signature Mojito", "category": "Drink", "price": 18, "desc": "Mint, lemon, and sparkling soda."},
    ]
    return render_template("menu.html", title="Menu", dishes=dishes)

@app.route("/reservation", methods=["GET", "POST"])
def reservation():
    if request.method == "POST":
        data = {
            "full_name": request.form.get("full_name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "guests": request.form.get("guests", "").strip(),
            "reservation_date": request.form.get("reservation_date", "").strip(),
            "reservation_time": request.form.get("reservation_time", "").strip(),
            "message": request.form.get("message", "").strip(),
        }

        if not all([data["full_name"], data["email"], data["phone"], data["guests"], data["reservation_date"], data["reservation_time"]]):
            flash("Please fill in all required fields.", "error")
            return render_template("reservation.html", title="Reservation", form=data)

        db = get_db()
        db.execute("""
            INSERT INTO reservations
            (full_name, email, phone, guests, reservation_date, reservation_time, message, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["full_name"], data["email"], data["phone"], int(data["guests"]),
            data["reservation_date"], data["reservation_time"], data["message"],
            datetime.now().isoformat(timespec="seconds")
        ))
        db.commit()
        flash("Your table reservation has been saved successfully.", "success")
        return redirect(url_for("reservation"))

    return render_template("reservation.html", title="Reservation", form={})

@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        rating = request.form.get("rating", "").strip()
        comments = request.form.get("comments", "").strip()

        if not all([full_name, email, rating, comments]):
            flash("Please complete all feedback fields.", "error")
            return render_template("feedback.html", title="Feedback")

        db = get_db()
        db.execute("""
            INSERT INTO feedback (full_name, email, rating, comments, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (full_name, email, int(rating), comments, datetime.now().isoformat(timespec="seconds")))
        db.commit()
        flash("Thank you! Your feedback has been saved.", "success")
        return redirect(url_for("feedback"))

    return render_template("feedback.html", title="Feedback")

@app.route("/about")
def about():
    return render_template("about.html", title="About")

@app.route("/dashboard")
def dashboard():
    db = get_db()
    total_reservations = db.execute("SELECT COUNT(*) AS c FROM reservations").fetchone()["c"]
    total_feedback = db.execute("SELECT COUNT(*) AS c FROM feedback").fetchone()["c"]
    avg_rating_row = db.execute("SELECT AVG(rating) AS avg_rating FROM feedback").fetchone()
    avg_rating = round(avg_rating_row["avg_rating"], 1) if avg_rating_row["avg_rating"] else 0
    recent_reservations = db.execute("SELECT * FROM reservations ORDER BY id DESC LIMIT 5").fetchall()
    recent_feedback = db.execute("SELECT * FROM feedback ORDER BY id DESC LIMIT 5").fetchall()
    return render_template(
        "dashboard.html",
        title="Dashboard",
        total_reservations=total_reservations,
        total_feedback=total_feedback,
        avg_rating=avg_rating,
        recent_reservations=recent_reservations,
        recent_feedback=recent_feedback
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DATABASE = "expenses.db"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
        """
    )
    connection.commit()
    connection.close()


def totals():
    connection = get_connection()
    total = connection.execute("SELECT COALESCE(SUM(amount), 0) AS total FROM expenses").fetchone()["total"]
    monthly = connection.execute(
        """
        SELECT strftime('%Y-%m', date) AS month, SUM(amount) AS total
        FROM expenses
        GROUP BY month
        ORDER BY month DESC
        """
    ).fetchall()
    categories = connection.execute(
        """
        SELECT category, SUM(amount) AS total
        FROM expenses
        GROUP BY category
        ORDER BY total DESC
        """
    ).fetchall()
    connection.close()
    return total, monthly, categories


@app.route("/")
def index():
    connection = get_connection()
    expenses = connection.execute("SELECT * FROM expenses ORDER BY date DESC, id DESC").fetchall()
    connection.close()
    total, monthly, categories = totals()
    return render_template(
        "index.html",
        expenses=expenses,
        total=total,
        monthly=monthly,
        categories=categories,
    )


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        connection = get_connection()
        connection.execute(
            "INSERT INTO expenses (description, amount, category, date) VALUES (?, ?, ?, ?)",
            (
                request.form["description"],
                float(request.form["amount"]),
                request.form["category"],
                request.form["date"],
            ),
        )
        connection.commit()
        connection.close()
        return redirect(url_for("index"))
    return render_template("form.html", expense=None, today=datetime.now().strftime("%Y-%m-%d"))


@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit(expense_id):
    connection = get_connection()
    expense = connection.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    if not expense:
        connection.close()
        return redirect(url_for("index"))
    if request.method == "POST":
        connection.execute(
            "UPDATE expenses SET description = ?, amount = ?, category = ?, date = ? WHERE id = ?",
            (
                request.form["description"],
                float(request.form["amount"]),
                request.form["category"],
                request.form["date"],
                expense_id,
            ),
        )
        connection.commit()
        connection.close()
        return redirect(url_for("index"))
    connection.close()
    return render_template("form.html", expense=expense, today=None)


@app.route("/delete/<int:expense_id>")
def delete(expense_id):
    connection = get_connection()
    connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    connection.commit()
    connection.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

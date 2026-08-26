import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DATABASE = "college.db"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            course TEXT NOT NULL,
            semester TEXT NOT NULL,
            city TEXT NOT NULL
        )
        """
    )
    connection.commit()
    connection.close()


@app.route("/")
def index():
    return redirect(url_for("students"))


@app.route("/students")
def students():
    q = request.args.get("q", "").strip()
    connection = get_connection()
    if q:
        like = f"%{q}%"
        rows = connection.execute(
            """
            SELECT * FROM students
            WHERE name LIKE ? OR email LIKE ? OR course LIKE ? OR city LIKE ?
            ORDER BY id DESC
            """,
            (like, like, like, like),
        ).fetchall()
    else:
        rows = connection.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    connection.close()
    return render_template("students.html", students=rows, q=q)


@app.route("/students/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        connection = get_connection()
        connection.execute(
            """
            INSERT INTO students (name, email, phone, course, semester, city)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                request.form["name"],
                request.form["email"],
                request.form["phone"],
                request.form["course"],
                request.form["semester"],
                request.form["city"],
            ),
        )
        connection.commit()
        connection.close()
        return redirect(url_for("students"))
    return render_template("form.html", student=None)


@app.route("/students/<int:student_id>")
def student_details(student_id):
    connection = get_connection()
    student = connection.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    connection.close()
    if not student:
        return redirect(url_for("students"))
    return render_template("details.html", student=student)


@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    connection = get_connection()
    student = connection.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    if not student:
        connection.close()
        return redirect(url_for("students"))
    if request.method == "POST":
        connection.execute(
            """
            UPDATE students
            SET name = ?, email = ?, phone = ?, course = ?, semester = ?, city = ?
            WHERE id = ?
            """,
            (
                request.form["name"],
                request.form["email"],
                request.form["phone"],
                request.form["course"],
                request.form["semester"],
                request.form["city"],
                student_id,
            ),
        )
        connection.commit()
        connection.close()
        return redirect(url_for("student_details", student_id=student_id))
    connection.close()
    return render_template("form.html", student=student)


@app.route("/students/<int:student_id>/delete")
def delete_student(student_id):
    connection = get_connection()
    connection.execute("DELETE FROM students WHERE id = ?", (student_id,))
    connection.commit()
    connection.close()
    return redirect(url_for("students"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

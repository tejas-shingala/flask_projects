import sqlite3
from datetime import date
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "sms-secret-key"
DATABASE = "sms.db"
ADMIN_USER = "admin"
ADMIN_PASS = "admin123"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            code TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            course_id INTEGER,
            FOREIGN KEY (course_id) REFERENCES courses(id)
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id)
        );
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            exam TEXT NOT NULL,
            score REAL NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (course_id) REFERENCES courses(id)
        );
        """
    )
    connection.commit()
    connection.close()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


@app.route("/")
def index():
    if session.get("admin"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        if request.form["username"] == ADMIN_USER and request.form["password"] == ADMIN_PASS:
            session["admin"] = True
            return redirect(url_for("dashboard"))
        error = "Invalid login."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    connection = get_connection()
    student_count = connection.execute("SELECT COUNT(*) AS c FROM students").fetchone()["c"]
    course_count = connection.execute("SELECT COUNT(*) AS c FROM courses").fetchone()["c"]
    connection.close()
    return render_template("dashboard.html", student_count=student_count, course_count=course_count)


@app.route("/courses")
@login_required
def courses():
    connection = get_connection()
    rows = connection.execute("SELECT * FROM courses ORDER BY name").fetchall()
    connection.close()
    return render_template("courses.html", courses=rows)


@app.route("/courses/add", methods=["POST"])
@login_required
def add_course():
    connection = get_connection()
    connection.execute(
        "INSERT INTO courses (name, code) VALUES (?, ?)",
        (request.form["name"], request.form["code"]),
    )
    connection.commit()
    connection.close()
    return redirect(url_for("courses"))


@app.route("/courses/<int:course_id>/delete")
@login_required
def delete_course(course_id):
    connection = get_connection()
    connection.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    connection.commit()
    connection.close()
    return redirect(url_for("courses"))


@app.route("/students")
@login_required
def students():
    q = request.args.get("q", "").strip()
    connection = get_connection()
    if q:
        like = f"%{q}%"
        rows = connection.execute(
            """
            SELECT students.*, courses.name AS course_name
            FROM students
            LEFT JOIN courses ON students.course_id = courses.id
            WHERE students.name LIKE ? OR students.email LIKE ? OR courses.name LIKE ?
            ORDER BY students.id DESC
            """,
            (like, like, like),
        ).fetchall()
    else:
        rows = connection.execute(
            """
            SELECT students.*, courses.name AS course_name
            FROM students
            LEFT JOIN courses ON students.course_id = courses.id
            ORDER BY students.id DESC
            """
        ).fetchall()
    course_list = connection.execute("SELECT * FROM courses ORDER BY name").fetchall()
    connection.close()
    return render_template("students.html", students=rows, courses=course_list, q=q)


@app.route("/students/add", methods=["POST"])
@login_required
def add_student():
    connection = get_connection()
    connection.execute(
        "INSERT INTO students (name, email, phone, course_id) VALUES (?, ?, ?, ?)",
        (
            request.form["name"],
            request.form["email"],
            request.form["phone"],
            request.form["course_id"] or None,
        ),
    )
    connection.commit()
    connection.close()
    return redirect(url_for("students"))


@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
@login_required
def edit_student(student_id):
    connection = get_connection()
    student = connection.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    course_list = connection.execute("SELECT * FROM courses ORDER BY name").fetchall()
    if not student:
        connection.close()
        return redirect(url_for("students"))
    if request.method == "POST":
        connection.execute(
            "UPDATE students SET name = ?, email = ?, phone = ?, course_id = ? WHERE id = ?",
            (
                request.form["name"],
                request.form["email"],
                request.form["phone"],
                request.form["course_id"] or None,
                student_id,
            ),
        )
        connection.commit()
        connection.close()
        return redirect(url_for("students"))
    connection.close()
    return render_template("edit_student.html", student=student, courses=course_list)


@app.route("/students/<int:student_id>/delete")
@login_required
def delete_student(student_id):
    connection = get_connection()
    connection.execute("DELETE FROM attendance WHERE student_id = ?", (student_id,))
    connection.execute("DELETE FROM marks WHERE student_id = ?", (student_id,))
    connection.execute("DELETE FROM students WHERE id = ?", (student_id,))
    connection.commit()
    connection.close()
    return redirect(url_for("students"))


@app.route("/attendance", methods=["GET", "POST"])
@login_required
def attendance():
    connection = get_connection()
    students_list = connection.execute("SELECT * FROM students ORDER BY name").fetchall()
    if request.method == "POST":
        connection.execute(
            "INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)",
            (request.form["student_id"], request.form["date"], request.form["status"]),
        )
        connection.commit()
        return redirect(url_for("attendance"))
    rows = connection.execute(
        """
        SELECT attendance.*, students.name AS student_name
        FROM attendance
        JOIN students ON attendance.student_id = students.id
        ORDER BY attendance.date DESC, attendance.id DESC
        """
    ).fetchall()
    connection.close()
    return render_template("attendance.html", students=students_list, rows=rows, today=date.today().isoformat())


@app.route("/marks", methods=["GET", "POST"])
@login_required
def marks():
    connection = get_connection()
    students_list = connection.execute("SELECT * FROM students ORDER BY name").fetchall()
    course_list = connection.execute("SELECT * FROM courses ORDER BY name").fetchall()
    if request.method == "POST":
        connection.execute(
            "INSERT INTO marks (student_id, course_id, exam, score) VALUES (?, ?, ?, ?)",
            (
                request.form["student_id"],
                request.form["course_id"],
                request.form["exam"],
                float(request.form["score"]),
            ),
        )
        connection.commit()
        return redirect(url_for("marks"))
    rows = connection.execute(
        """
        SELECT marks.*, students.name AS student_name, courses.name AS course_name
        FROM marks
        JOIN students ON marks.student_id = students.id
        JOIN courses ON marks.course_id = courses.id
        ORDER BY marks.id DESC
        """
    ).fetchall()
    connection.close()
    return render_template("marks.html", students=students_list, courses=course_list, rows=rows)


@app.route("/reports")
@login_required
def reports():
    connection = get_connection()
    attendance_report = connection.execute(
        """
        SELECT students.name,
               SUM(CASE WHEN attendance.status = 'Present' THEN 1 ELSE 0 END) AS present,
               COUNT(attendance.id) AS total
        FROM students
        LEFT JOIN attendance ON students.id = attendance.student_id
        GROUP BY students.id
        ORDER BY students.name
        """
    ).fetchall()
    marks_report = connection.execute(
        """
        SELECT students.name, courses.name AS course_name, AVG(marks.score) AS average
        FROM students
        JOIN marks ON students.id = marks.student_id
        JOIN courses ON marks.course_id = courses.id
        GROUP BY students.id, courses.id
        ORDER BY students.name
        """
    ).fetchall()
    connection.close()
    return render_template("reports.html", attendance_report=attendance_report, marks_report=marks_report)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

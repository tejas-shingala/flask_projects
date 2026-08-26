import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)
DATABASE = "api.db"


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
            course TEXT NOT NULL
        )
        """
    )
    count = connection.execute("SELECT COUNT(*) AS c FROM students").fetchone()["c"]
    if count == 0:
        connection.executemany(
            "INSERT INTO students (name, course) VALUES (?, ?)",
            [("Rahul", "BCA"), ("Priya", "MCA")],
        )
    connection.commit()
    connection.close()


def row_to_dict(row):
    return {"id": row["id"], "name": row["name"], "course": row["course"]}


@app.route("/api/students", methods=["GET"])
def get_students():
    connection = get_connection()
    students = connection.execute("SELECT * FROM students").fetchall()
    connection.close()
    return jsonify([row_to_dict(s) for s in students])


@app.route("/api/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    connection = get_connection()
    student = connection.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    connection.close()
    if not student:
        return jsonify({"error": "Student not found"}), 404
    return jsonify(row_to_dict(student))


@app.route("/api/students", methods=["POST"])
def create_student():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    course = data.get("course")
    if not name or not course:
        return jsonify({"error": "name and course are required"}), 400
    connection = get_connection()
    cursor = connection.execute("INSERT INTO students (name, course) VALUES (?, ?)", (name, course))
    connection.commit()
    student_id = cursor.lastrowid
    connection.close()
    return jsonify({"id": student_id, "name": name, "course": course}), 201


@app.route("/api/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    course = data.get("course")
    if not name or not course:
        return jsonify({"error": "name and course are required"}), 400
    connection = get_connection()
    student = connection.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    if not student:
        connection.close()
        return jsonify({"error": "Student not found"}), 404
    connection.execute("UPDATE students SET name = ?, course = ? WHERE id = ?", (name, course, student_id))
    connection.commit()
    connection.close()
    return jsonify({"id": student_id, "name": name, "course": course})


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    connection = get_connection()
    student = connection.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
    if not student:
        connection.close()
        return jsonify({"error": "Student not found"}), 404
    connection.execute("DELETE FROM students WHERE id = ?", (student_id,))
    connection.commit()
    connection.close()
    return jsonify({"message": "Student deleted"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

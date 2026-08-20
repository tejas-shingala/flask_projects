import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DATABASE = "todo.db"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
        """
    )
    connection.commit()
    connection.close()


@app.route("/")
def index():
    connection = get_connection()
    tasks = connection.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    connection.close()
    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=["POST"])
def add():
    title = request.form["title"].strip()
    if title:
        connection = get_connection()
        connection.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
        connection.commit()
        connection.close()
    return redirect(url_for("index"))


@app.route("/complete/<int:task_id>")
def complete(task_id):
    connection = get_connection()
    task = connection.execute("SELECT completed FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if task:
        new_status = 0 if task["completed"] else 1
        connection.execute("UPDATE tasks SET completed = ? WHERE id = ?", (new_status, task_id))
        connection.commit()
    connection.close()
    return redirect(url_for("index"))


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit(task_id):
    connection = get_connection()
    task = connection.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not task:
        connection.close()
        return redirect(url_for("index"))
    if request.method == "POST":
        title = request.form["title"].strip()
        if title:
            connection.execute("UPDATE tasks SET title = ? WHERE id = ?", (title, task_id))
            connection.commit()
        connection.close()
        return redirect(url_for("index"))
    connection.close()
    return render_template("edit.html", task=task)


@app.route("/delete/<int:task_id>")
def delete(task_id):
    connection = get_connection()
    connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    connection.commit()
    connection.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

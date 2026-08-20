import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "my-secret-key"
DATABASE = "quiz.db"

QUESTIONS = [
    {
        "id": 1,
        "question": "Which language is Flask written in?",
        "options": ["Java", "Python", "C++", "PHP"],
        "answer": "Python",
    },
    {
        "id": 2,
        "question": "Which function loads an HTML file in Flask?",
        "options": ["render_template()", "send_file()", "jsonify()", "redirect()"],
        "answer": "render_template()",
    },
    {
        "id": 3,
        "question": "Which HTTP method is used to submit a form?",
        "options": ["GET", "POST", "PUT", "DELETE"],
        "answer": "POST",
    },
    {
        "id": 4,
        "question": "SQLite is a type of?",
        "options": ["Database", "Web server", "CSS framework", "Template engine"],
        "answer": "Database",
    },
    {
        "id": 5,
        "question": "session in Flask is used to store?",
        "options": ["CSS files", "User data across requests", "SQL queries", "Static images"],
        "answer": "User data across requests",
    },
]


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS leaderboard (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            score INTEGER NOT NULL
        )
        """
    )
    connection.commit()
    connection.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/start", methods=["POST"])
def start():
    session["name"] = request.form["name"].strip() or "Guest"
    session["score"] = 0
    session["index"] = 0
    session["saved"] = False
    return redirect(url_for("question"))


@app.route("/question", methods=["GET", "POST"])
def question():
    if "index" not in session:
        return redirect(url_for("home"))
    index = session["index"]
    if request.method == "POST":
        selected = request.form.get("option")
        if selected == QUESTIONS[index]["answer"]:
            session["score"] = session.get("score", 0) + 1
        session["index"] = index + 1
        if session["index"] >= len(QUESTIONS):
            return redirect(url_for("result"))
        return redirect(url_for("question"))
    q = QUESTIONS[index]
    return render_template("question.html", question=q, number=index + 1, total=len(QUESTIONS))


@app.route("/result")
def result():
    if "score" not in session:
        return redirect(url_for("home"))
    score = session.get("score", 0)
    name = session.get("name", "Guest")
    if not session.get("saved"):
        connection = get_connection()
        connection.execute("INSERT INTO leaderboard (name, score) VALUES (?, ?)", (name, score))
        connection.commit()
        connection.close()
        session["saved"] = True
    return render_template("result.html", name=name, score=score, total=len(QUESTIONS))


@app.route("/leaderboard")
def leaderboard():
    connection = get_connection()
    rows = connection.execute("SELECT name, score FROM leaderboard ORDER BY score DESC, id DESC LIMIT 10").fetchall()
    connection.close()
    return render_template("leaderboard.html", rows=rows)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

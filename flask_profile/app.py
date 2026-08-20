from flask import Flask, render_template

app = Flask(__name__)


@app.route("/")
def home():
    skills = ["Python", "Flask", "Django", "Data Science", "AWS"]
    return render_template("index.html", name="Madhav", skills=skills)


@app.route("/about")
def about():
    technologies = ["Python", "Flask", "HTML", "CSS", "SQLite"]
    return render_template("about.html", technologies=technologies)


@app.route("/contact")
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(debug=True)

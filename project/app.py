# I received assistance from ChatGPT, Khan Academy, YouTube, and the CS50 documentation
# for guidance and clarification while developing this project.
# All code was written, tested, and understood by me.

from flask import Flask, render_template, request, redirect
from cs50 import SQL

app = Flask(__name__)

# Database
db = SQL("sqlite:///travel.db")


@app.route("/")
def index():
    countries = db.execute("SELECT * FROM countries")
    return render_template("index.html", countries=countries)


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        country = request.form.get("country")
        visited = request.form.get("visited")

        if not country:
            return redirect("/")

        db.execute(
            "INSERT INTO countries (country, visited) VALUES (?, ?)",
            country,
            visited
        )

        return redirect("/")

    return render_template("add.html")

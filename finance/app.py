import os
from datetime import datetime

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""

    user_id = session["user_id"]

    # Cash
    rows = db.execute("SELECT cash FROM users WHERE id = ?", user_id)
    cash = rows[0]["cash"]

    # Total shares owned per symbol (buys positive, sells negative)
    holdings = db.execute(
        """
        SELECT symbol, SUM(CASE WHEN type = 'BUY' THEN shares ELSE -shares END) AS total_shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING total_shares > 0
        """,
        user_id
    )

    portfolio = []
    stocks_total = 0.0

    for h in holdings:
        symbol = h["symbol"]
        shares = h["total_shares"]

        quote = lookup(symbol)
        if quote is None:
            # If lookup fails, skip (should be rare)
            continue

        price = quote["price"]
        total_value = shares * price
        stocks_total += total_value

        portfolio.append({
            "symbol": symbol,
            "name": quote["name"],
            "shares": shares,
            "price": price,
            "total": total_value
        })

    grand_total = stocks_total + cash

    return render_template(
        "index.html",
        portfolio=portfolio,
        cash=cash,
        stocks_total=stocks_total,
        grand_total=grand_total
    )


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""

    if request.method == "GET":
        return render_template("buy.html")

    # POST
    symbol = request.form.get("symbol")
    shares = request.form.get("shares")

    if not symbol:
        return apology("must provide symbol")

    quote = lookup(symbol)
    if quote is None:
        return apology("invalid symbol")

    if not shares:
        return apology("must provide shares")

    try:
        shares = int(shares)
    except ValueError:
        return apology("shares must be an integer")

    if shares <= 0:
        return apology("shares must be positive")

    user_id = session["user_id"]

    # Check cash
    cash = db.execute("SELECT cash FROM users WHERE id = ?", user_id)[0]["cash"]

    cost = shares * quote["price"]
    if cost > cash:
        return apology("can't afford")

    # Record transaction
    db.execute(
        "INSERT INTO transactions (user_id, symbol, shares, price, transacted, type) VALUES (?, ?, ?, ?, ?, 'BUY')",
        user_id,
        quote["symbol"],
        shares,
        quote["price"],
        datetime.now().isoformat(sep=" ", timespec="seconds"),
    )

    # Update cash
    db.execute("UPDATE users SET cash = cash - ? WHERE id = ?", cost, user_id)

    flash("Bought!")
    return redirect("/")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""

    user_id = session["user_id"]

    transactions = db.execute(
        """
        SELECT type, symbol, shares, price, transacted
        FROM transactions
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        user_id
    )

    return render_template("history.html", transactions=transactions)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    if request.method == "GET":
        return render_template("login.html")

    # POST
    username = request.form.get("username")
    password = request.form.get("password")

    if not username:
        return apology("must provide username", 403)

    if not password:
        return apology("must provide password", 403)

    rows = db.execute("SELECT * FROM users WHERE username = ?", username)

    if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
        return apology("invalid username and/or password", 403)

    session["user_id"] = rows[0]["id"]
    return redirect("/")


@app.route("/logout")
def logout():
    """Log user out"""
    session.clear()
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote"""

    if request.method == "GET":
        return render_template("quote.html")

    symbol = request.form.get("symbol")

    if not symbol:
        return apology("must provide symbol")

    quote = lookup(symbol)
    if quote is None:
        return apology("invalid symbol")

    return render_template("quoted.html", quote=quote)


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""

    if request.method == "GET":
        return render_template("register.html")

    username = request.form.get("username")
    password = request.form.get("password")
    confirmation = request.form.get("confirmation")

    if not username:
        return apology("must provide username")

    if not password:
        return apology("must provide password")

    if not confirmation:
        return apology("must confirm password")

    if password != confirmation:
        return apology("passwords must match")

    # Insert user
    try:
        new_id = db.execute(
            "INSERT INTO users (username, hash) VALUES (?, ?)",
            username,
            generate_password_hash(password)
        )
    except ValueError:
        return apology("username already exists")

    session["user_id"] = new_id
    return redirect("/")


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""

    user_id = session["user_id"]

    # Symbols user currently owns
    owned = db.execute(
        """
        SELECT symbol, SUM(CASE WHEN type = 'BUY' THEN shares ELSE -shares END) AS total_shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING total_shares > 0
        """,
        user_id
    )

    symbols = [row["symbol"] for row in owned]

    if request.method == "GET":
        return render_template("sell.html", symbols=symbols)

    symbol = request.form.get("symbol")
    shares = request.form.get("shares")

    if not symbol:
        return apology("must select symbol")

    if symbol not in symbols:
        return apology("you don't own that stock")

    if not shares:
        return apology("must provide shares")

    try:
        shares = int(shares)
    except ValueError:
        return apology("shares must be an integer")

    if shares <= 0:
        return apology("shares must be positive")

    # How many shares user owns of that symbol
    owned_shares = db.execute(
        """
        SELECT SUM(CASE WHEN type = 'BUY' THEN shares ELSE -shares END) AS total_shares
        FROM transactions
        WHERE user_id = ? AND symbol = ?
        """,
        user_id, symbol
    )[0]["total_shares"]

    if shares > owned_shares:
        return apology("too many shares")

    quote = lookup(symbol)
    if quote is None:
        return apology("invalid symbol")

    proceeds = shares * quote["price"]

    # Record transaction
    db.execute(
        "INSERT INTO transactions (user_id, symbol, shares, price, transacted, type) VALUES (?, ?, ?, ?, ?, 'SELL')",
        user_id,
        symbol,
        shares,
        quote["price"],
        datetime.now().isoformat(sep=" ", timespec="seconds"),
    )

    # Update cash
    db.execute("UPDATE users SET cash = cash + ? WHERE id = ?", proceeds, user_id)

    flash("Sold!")
    return redirect("/")


# -------- Personal Touch: Add Cash --------
@app.route("/add_cash", methods=["GET", "POST"])
@login_required
def add_cash():
    """Allow user to add additional cash (personal touch)"""

    if request.method == "GET":
        return render_template("add_cash.html")

    amount = request.form.get("amount")
    if not amount:
        return apology("must provide amount")

    try:
        amount = float(amount)
    except ValueError:
        return apology("amount must be a number")

    if amount <= 0:
        return apology("amount must be positive")

    user_id = session["user_id"]
    db.execute("UPDATE users SET cash = cash + ? WHERE id = ?", amount, user_id)

    flash("Cash added!")
    return redirect("/")

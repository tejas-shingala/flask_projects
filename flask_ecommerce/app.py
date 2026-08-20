import sqlite3
from datetime import datetime
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "shop-secret-key"
DATABASE = "shop.db"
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
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT NOT NULL,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            stock INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            total REAL NOT NULL,
            created TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
        """
    )
    count = connection.execute("SELECT COUNT(*) AS c FROM products").fetchone()["c"]
    if count == 0:
        connection.executemany(
            "INSERT INTO products (name, description, price, category, stock) VALUES (?, ?, ?, ?, ?)",
            [
                ("Python Book", "Beginner Python programming book", 499.0, "Books", 20),
                ("USB Mouse", "Wireless optical mouse", 799.0, "Electronics", 15),
                ("Notebook", "A5 ruled notebook", 99.0, "Stationery", 50),
                ("Water Bottle", "Steel water bottle 1 litre", 349.0, "Lifestyle", 25),
                ("Headphones", "Over-ear wired headphones", 1299.0, "Electronics", 10),
            ],
        )
    connection.commit()
    connection.close()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)

    return wrapped


def get_cart():
    return session.get("cart", {})


def cart_items():
    cart = get_cart()
    if not cart:
        return [], 0
    ids = list(cart.keys())
    placeholders = ",".join("?" * len(ids))
    connection = get_connection()
    products = connection.execute(f"SELECT * FROM products WHERE id IN ({placeholders})", ids).fetchall()
    connection.close()
    items = []
    total = 0
    for product in products:
        qty = int(cart[str(product["id"])])
        subtotal = product["price"] * qty
        total += subtotal
        items.append({"product": product, "quantity": qty, "subtotal": subtotal})
    return items, total


@app.route("/")
def home():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    connection = get_connection()
    categories = [row["category"] for row in connection.execute("SELECT DISTINCT category FROM products ORDER BY category")]
    query = "SELECT * FROM products WHERE 1=1"
    params = []
    if q:
        query += " AND (name LIKE ? OR description LIKE ?)"
        params.extend([f"%{q}%", f"%{q}%"])
    if category:
        query += " AND category = ?"
        params.append(category)
    products = connection.execute(query, params).fetchall()
    connection.close()
    return render_template("home.html", products=products, categories=categories, q=q, category=category)


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    connection = get_connection()
    product = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    connection.close()
    if not product:
        return redirect(url_for("home"))
    return render_template("product.html", product=product)


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        connection = get_connection()
        existing = connection.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (request.form["username"], request.form["email"]),
        ).fetchone()
        if existing:
            error = "Username or email already exists."
        else:
            connection.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (
                    request.form["username"],
                    request.form["email"],
                    generate_password_hash(request.form["password"]),
                ),
            )
            connection.commit()
            user = connection.execute(
                "SELECT id FROM users WHERE username = ?",
                (request.form["username"],),
            ).fetchone()
            connection.close()
            session["user_id"] = user["id"]
            session["username"] = request.form["username"]
            return redirect(url_for("home"))
        connection.close()
    return render_template("register.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        connection = get_connection()
        user = connection.execute("SELECT * FROM users WHERE username = ?", (request.form["username"],)).fetchone()
        connection.close()
        if user and check_password_hash(user["password_hash"], request.form["password"]):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("home"))
        error = "Invalid username or password."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("username", None)
    return redirect(url_for("home"))


@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    qty = int(request.form.get("quantity", 1))
    cart = get_cart()
    key = str(product_id)
    cart[key] = cart.get(key, 0) + qty
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/cart")
def cart():
    items, total = cart_items()
    return render_template("cart.html", items=items, total=total)


@app.route("/cart/remove/<int:product_id>")
def remove_from_cart(product_id):
    cart = get_cart()
    cart.pop(str(product_id), None)
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items, total = cart_items()
    if not items:
        return redirect(url_for("cart"))
    if request.method == "POST":
        connection = get_connection()
        cursor = connection.execute(
            "INSERT INTO orders (user_id, total, created) VALUES (?, ?, ?)",
            (session["user_id"], total, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )
        order_id = cursor.lastrowid
        for item in items:
            connection.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
                (order_id, item["product"]["id"], item["quantity"], item["product"]["price"]),
            )
            connection.execute(
                "UPDATE products SET stock = stock - ? WHERE id = ?",
                (item["quantity"], item["product"]["id"]),
            )
        connection.commit()
        connection.close()
        session["cart"] = {}
        return redirect(url_for("orders"))
    return render_template("checkout.html", items=items, total=total)


@app.route("/orders")
@login_required
def orders():
    connection = get_connection()
    rows = connection.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC",
        (session["user_id"],),
    ).fetchall()
    connection.close()
    return render_template("orders.html", orders=rows)


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        if request.form["username"] == ADMIN_USER and request.form["password"] == ADMIN_PASS:
            session["admin"] = True
            return redirect(url_for("admin_products"))
        error = "Invalid admin login."
    return render_template("admin_login.html", error=error)


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("home"))


@app.route("/admin/products", methods=["GET", "POST"])
@admin_required
def admin_products():
    connection = get_connection()
    if request.method == "POST":
        connection.execute(
            "INSERT INTO products (name, description, price, category, stock) VALUES (?, ?, ?, ?, ?)",
            (
                request.form["name"],
                request.form["description"],
                float(request.form["price"]),
                request.form["category"],
                int(request.form["stock"]),
            ),
        )
        connection.commit()
        return redirect(url_for("admin_products"))
    products = connection.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    connection.close()
    return render_template("admin_products.html", products=products)


@app.route("/admin/products/<int:product_id>/delete")
@admin_required
def admin_delete_product(product_id):
    connection = get_connection()
    connection.execute("DELETE FROM products WHERE id = ?", (product_id,))
    connection.commit()
    connection.close()
    return redirect(url_for("admin_products"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

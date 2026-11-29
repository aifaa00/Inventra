from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///inventra.db"
db = SQLAlchemy(app)

# ---------- MODELS ----------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(10), default="user")
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_code = db.Column(db.String(20), unique=True)
    name = db.Column(db.String(120), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"))
    quantity = db.Column(db.Integer, default=0)
    reorder_level = db.Column(db.Integer, default=5)
    unit_price = db.Column(db.Float, default=0.0)
    supplier = db.Column(db.String(100))
    description = db.Column(db.Text)
    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    category = db.relationship("Category")

class StockMovement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"))
    change = db.Column(db.Integer)
    note = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    product = db.relationship("Product")

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(120))
    message = db.Column(db.Text)
    rating = db.Column(db.Integer, default=5)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ---------- HELPERS ----------
def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return f(*a, **kw)
    return wrapper

def admin_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if session.get("role") != "admin":
            flash("Admins only.", "danger")
            return redirect(url_for("dashboard"))
        return f(*a, **kw)
    return wrapper

def generate_item_code():
    last = Product.query.order_by(Product.id.desc()).first()
    next_id = (last.id + 1) if last else 1
    return f"INV-{next_id:04d}"

@app.context_processor
def inject_globals():
    return {"categories": Category.query.all()}

# ---------- PUBLIC ROUTES ----------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        fb = Feedback(name=request.form["name"], email=request.form["email"],
                      message=request.form["message"],
                      rating=int(request.form.get("rating", 5)))
        db.session.add(fb); db.session.commit()
        flash("Thanks for your feedback!", "success")
        return redirect(url_for("contact"))
    return render_template("contact.html")

# ---------- AUTH ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        if User.query.filter_by(email=request.form["email"]).first():
            flash("Email already registered.", "danger")
            return redirect(url_for("register"))
        user = User(full_name=request.form["full_name"], email=request.form["email"],
                    password_hash=generate_password_hash(request.form["password"]))
        db.session.add(user); db.session.commit()
        flash("Account created. Please log in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()
        if user and user.is_active and check_password_hash(user.password_hash, request.form["password"]):
            session["user_id"] = user.id
            session["name"] = user.full_name
            session["role"] = user.role
            return redirect(url_for("dashboard"))
        flash("Invalid credentials.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

# ---------- DASHBOARD ----------
@app.route("/dashboard")
@login_required
def dashboard():
    if session["role"] == "admin":
        products = Product.query.all()
    else:
        products = Product.query.filter_by(owner_id=session["user_id"]).all()

    stats = {
        "total_items": len(products),
        "total_quantity": sum(p.quantity for p in products),
        "total_value": round(sum(p.quantity * p.unit_price for p in products), 2),
        "low_stock_items": [p for p in products if 0 < p.quantity <= p.reorder_level],
        "out_of_stock": [p for p in products if p.quantity == 0],
        "recent_movements": StockMovement.query.order_by(StockMovement.timestamp.desc()).limit(5).all(),
    }
    if session["role"] == "admin":
        stats["total_users"] = User.query.count()
        stats["total_feedback"] = Feedback.query.count()
        return render_template("dashboard_admin.html", **stats)
    return render_template("dashboard_user.html", **stats)

# ---------- PRODUCTS ----------
@app.route("/products")
@login_required
def products():
    q = request.args.get("q", "")
    cat = request.args.get("category", type=int)
    query = Product.query
    if session["role"] != "admin":
        query = query.filter_by(owner_id=session["user_id"])
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%") | Product.item_code.ilike(f"%{q}%"))
    if cat:
        query = query.filter_by(category_id=cat)
    return render_template("products.html", products=query.all())

@app.route("/products/add", methods=["GET", "POST"])
@login_required
def add_product():
    if request.method == "POST":
        p = Product(item_code=generate_item_code(), name=request.form["name"],
                    category_id=request.form["category_id"],
                    quantity=int(request.form["quantity"]),
                    reorder_level=int(request.form["reorder_level"]),
                    unit_price=float(request.form["unit_price"]),
                    supplier=request.form["supplier"],
                    description=request.form["description"],
                    owner_id=session["user_id"])
        db.session.add(p); db.session.commit()
        flash("Item added.", "success")
        return redirect(url_for("products"))
    return render_template("product_form.html", product=None)

@app.route("/products/<int:pid>/stock", methods=["POST"])
@login_required
def adjust_stock(pid):
    p = Product.query.get_or_404(pid)
    change = int(request.form["change"])
    p.quantity = max(0, p.quantity + change)
    db.session.add(StockMovement(product_id=p.id, change=change, note=request.form.get("note", "")))
    db.session.commit()
    return redirect(url_for("products"))

@app.route("/products/<int:pid>/delete", methods=["POST"])
@login_required
def delete_product(pid):
    p = Product.query.get_or_404(pid)
    db.session.delete(p); db.session.commit()
    flash("Item deleted.", "info")
    return redirect(url_for("products"))

# ---------- ADMIN ----------
@app.route("/admin/users")
@login_required
@admin_required
def admin_users():
    return render_template("users.html", users=User.query.all())

@app.route("/admin/users/<int:uid>/toggle", methods=["POST"])
@login_required
@admin_required
def toggle_user(uid):
    u = User.query.get_or_404(uid)
    u.is_active = not u.is_active
    db.session.commit()
    return redirect(url_for("admin_users"))

@app.route("/admin/categories", methods=["GET", "POST"])
@login_required
@admin_required
def admin_categories():
    if request.method == "POST":
        db.session.add(Category(name=request.form["name"])); db.session.commit()
    return render_template("categories.html")

@app.route("/admin/feedback")
@login_required
@admin_required
def admin_feedback():
    return render_template("feedback.html", items=Feedback.query.order_by(Feedback.created_at.desc()).all())

# ---------- SETUP ----------
def seed():
    db.create_all()
    if not User.query.filter_by(role="admin").first():
        db.session.add(User(full_name="Admin", email="admin@inventra.com",
                            password_hash=generate_password_hash("admin123"), role="admin"))
    if not Category.query.first():
        for c in ["Electronics", "Grocery", "Stationery", "Clothing", "Hardware"]:
            db.session.add(Category(name=c))
    db.session.commit()

if __name__ == "__main__":
    with app.app_context():
        seed()
    app.run(debug=True)
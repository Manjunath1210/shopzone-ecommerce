import os, sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-this-practice-secret")
DATABASE = os.environ.get("DATABASE_PATH", "/data/shopzone.db")
PRODUCTS = [
 {"id":1,"name":"Wireless Headphones","price":1499,"emoji":"🎧","description":"Clear sound for everyday listening"},
 {"id":2,"name":"Smart Watch","price":2499,"emoji":"⌚","description":"A smart companion for your day"},
 {"id":3,"name":"Wireless Mouse","price":599,"emoji":"🖱️","description":"Comfortable wireless control"}
]
def get_db():
 if "db" not in g:
  os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
  g.db=sqlite3.connect(DATABASE); g.db.row_factory=sqlite3.Row
 return g.db
@app.teardown_appcontext
def close_db(error=None):
 db=g.pop("db",None)
 if db is not None: db.close()
def init_db():
 db=get_db()
 db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL)")
 db.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,items TEXT NOT NULL,total INTEGER NOT NULL,created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
 db.commit()
@app.before_request
def setup_database(): init_db()
def login_required(fn):
 @wraps(fn)
 def wrapped(*a,**kw):
  if "user_id" not in session:
   flash("Please log in first."); return redirect(url_for("login"))
  return fn(*a,**kw)
 return wrapped
def cart_items():
 ids=session.get("cart",[]); result=[]
 for p in PRODUCTS:
  q=ids.count(p["id"])
  if q: result.append({**p,"quantity":q,"subtotal":q*p["price"]})
 return result
@app.route("/")
def home(): return render_template("index.html",products=PRODUCTS)
@app.route("/register",methods=["GET","POST"])
def register():
 if request.method=="POST":
  name=request.form.get("name","").strip(); email=request.form.get("email","").strip().lower(); password=request.form.get("password","")
  if not name or not email or len(password)<6:
   flash("Enter your name, email and a password of at least 6 characters.")
  else:
   try:
    db=get_db(); db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",(name,email,generate_password_hash(password))); db.commit()
    flash("Registration successful. Please log in."); return redirect(url_for("login"))
   except sqlite3.IntegrityError: flash("That email is already registered.")
 return render_template("register.html")
@app.route("/login",methods=["GET","POST"])
def login():
 if request.method=="POST":
  email=request.form.get("email","").strip().lower(); password=request.form.get("password","")
  user=get_db().execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
  if user and check_password_hash(user["password_hash"],password):
   session["user_id"]=user["id"]; session["user_name"]=user["name"]; flash("Welcome back!"); return redirect(url_for("home"))
  flash("Invalid email or password.")
 return render_template("login.html")
@app.route("/logout")
def logout(): session.clear(); flash("You have been logged out."); return redirect(url_for("home"))
@app.route("/add-to-cart/<int:product_id>",methods=["POST"])
def add_to_cart(product_id):
 if any(p["id"]==product_id for p in PRODUCTS):
  cart=session.get("cart",[]); cart.append(product_id); session["cart"]=cart; flash("Product added to your cart.")
 return redirect(url_for("home"))
@app.route("/cart")
def cart():
 items=cart_items(); return render_template("cart.html",items=items,total=sum(x["subtotal"] for x in items))
@app.route("/cart/remove/<int:product_id>",methods=["POST"])
def remove_from_cart(product_id):
 cart=session.get("cart",[])
 if product_id in cart: cart.remove(product_id)
 session["cart"]=cart; return redirect(url_for("cart"))
@app.route("/checkout",methods=["POST"])
@login_required
def checkout():
 items=cart_items()
 if not items: flash("Your cart is empty."); return redirect(url_for("cart"))
 total=sum(x["subtotal"] for x in items); summary="; ".join(f'{x["name"]} x {x["quantity"]}' for x in items)
 db=get_db(); db.execute("INSERT INTO orders(user_id,items,total) VALUES(?,?,?)",(session["user_id"],summary,total)); db.commit()
 session["cart"]=[]; flash("Demo order placed successfully."); return redirect(url_for("orders"))
@app.route("/orders")
@login_required
def orders():
 rows=get_db().execute("SELECT id,items,total,created_at FROM orders WHERE user_id=? ORDER BY id DESC",(session["user_id"],)).fetchall()
 return render_template("orders.html",orders=rows)
@app.route("/health")
def health(): return {"status":"ok"}
if __name__=="__main__": app.run(host="0.0.0.0",port=5000)

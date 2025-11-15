# routes/admin_routes.py
from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from controllers.UserManager import UserManager
from controllers.BookManager import BookManager

admin_bp = Blueprint("admin", __name__, template_folder="templates", static_folder="static")

um = UserManager()
bm = BookManager()

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("user.signin"))
        user = um.get(session["user_id"])
        if not user or user["is_admin"] != 1:
            return redirect(url_for("user.home"))
        return f(*args, **kwargs)
    return wrapped

@admin_bp.route("/signin", methods=["GET", "POST"])
def admin_signin():
    if request.method == "POST":
        email = request.form.get("email","").strip()
        password = request.form.get("password","").strip()
        u = um.signin(email, password)
        if u and u["is_admin"] == 1:
            session["user_id"] = u["id"]
            return redirect(url_for("admin.home"))
        return render_template("admin_signin.html", error="Invalid admin credentials")
    return render_template("admin_signin.html")

@admin_bp.route("/")
@admin_required
def home():
    books = bm.list()
    users = um.list()
    return render_template("admin_home.html", books=books, users=users)

@admin_bp.route("/books/add", methods=["GET","POST"])
@admin_required
def add_book():
    if request.method == "POST":
        title = request.form.get("title","").strip()
        author = request.form.get("author","").strip()
        total = int(request.form.get("total",1))
        desc = request.form.get("description","").strip()
        bm.add(title, author, total, desc)
        flash("Added book")
        return redirect(url_for("admin.home"))
    return render_template("add_book.html")

@admin_bp.route("/books/<int:book_id>/edit", methods=["GET","POST"])
@admin_required
def edit_book(book_id):
    book = bm.get(book_id)
    if request.method == "POST":
        bm.update(book_id, request.form.get("title","").strip(),
                  request.form.get("author","").strip(),
                  int(request.form.get("total",1)),
                  request.form.get("description","").strip())
        flash("Updated")
        return redirect(url_for("admin.home"))
    return render_template("edit_book.html", book=book)

@admin_bp.route("/books/<int:book_id>/delete", methods=["POST"])
@admin_required
def delete_book(book_id):
    bm.delete(book_id)
    flash("Deleted")
    return redirect(url_for("admin.home"))

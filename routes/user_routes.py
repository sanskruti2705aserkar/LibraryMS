# routes/user_routes.py
from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from controllers.UserManager import UserManager
from controllers.BookManager import BookManager

user_bp = Blueprint("user", __name__, template_folder="templates", static_folder="static")

um = UserManager()
bm = BookManager()

@user_bp.route("/")
def home():
    user = None
    if "user_id" in session:
        user = um.get(session["user_id"])
    books = bm.list()
    return render_template("home.html", user=user, books=books)

@user_bp.route("/signin", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        user = um.signin(email, password)
        if user:
            session["user_id"] = user["id"]
            return redirect(url_for("user.home"))
        else:
            return render_template("signin.html", error="Email or password incorrect")
    return render_template("signin.html")

@user_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name","").strip()
        email = request.form.get("email","").strip()
        password = request.form.get("password","").strip()
        if not name or not email or not password:
            return render_template("signup.html", error="All fields required")
        res = um.signup(name, email, password)
        if res == "exists":
            return render_template("signup.html", error="User exists")
        flash("Registered. Please sign in.")
        return redirect(url_for("user.signin"))
    return render_template("signup.html")

@user_bp.route("/signout")
def signout():
    session.pop("user_id", None)
    return redirect(url_for("user.home"))

@user_bp.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect(url_for("user.signin"))
    u = um.get(session["user_id"])
    reserved = bm.reserved_by_user(u["id"])
    # option: convert reserved ids to book dicts for display
    reserved_books = [bm.get(bid) for bid in reserved]
    return render_template("profile.html", user=u, reserved=reserved_books)

@user_bp.route("/profile/update", methods=["POST"])
def profile_update():
    if "user_id" not in session:
        return redirect(url_for("user.signin"))
    name = request.form.get("name","").strip()
    email = request.form.get("email","").strip()
    password = request.form.get("password","")
    bio = request.form.get("bio","")
    um.update(session["user_id"], name, email, password, bio)
    flash("Updated profile")
    return redirect(url_for("user.profile"))

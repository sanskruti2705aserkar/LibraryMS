# routes/book_routes.py
from flask import Blueprint, render_template, request, session, redirect, url_for
from controllers.BookManager import BookManager
from controllers.UserManager import UserManager

book_bp = Blueprint("book", __name__, template_folder="templates", static_folder="static")

bm = BookManager()
um = UserManager()

@book_bp.route("/books")
def books():
    books = bm.list()
    user_books = []
    if "user_id" in session:
        user_books = bm.reserved_by_user(session["user_id"])
    return render_template("books.html", books=books, user_books=user_books)

@book_bp.route("/books/<int:book_id>")
def book_view(book_id):
    book = bm.get(book_id)
    if not book:
        return render_template("book_view.html", error="No book found")
    user_books = []
    if "user_id" in session:
        user_books = bm.reserved_by_user(session["user_id"])
    return render_template("book_view.html", book=book, user_books=user_books)

@book_bp.route("/books/search")
def search():
    kw = request.args.get("keyword","").strip()
    if not kw:
        return redirect(url_for("book.books"))
    results = bm.search(kw)
    return render_template("books.html", books=results, search=True, keyword=kw)

@book_bp.route("/books/<int:book_id>/reserve", methods=["POST"])
def reserve(book_id):
    if "user_id" not in session:
        return redirect(url_for("user.signin"))
    success = bm.reserve(session["user_id"], book_id)
    if not success:
        return render_template("book_view.html", book=bm.get(book_id), error="Unable to reserve (maybe unavailable or already reserved).")
    return redirect(url_for("user.profile"))

@book_bp.route("/books/<int:book_id>/return", methods=["POST"])
def return_book(book_id):
    if "user_id" not in session:
        return redirect(url_for("user.signin"))
    bm.return_book(session["user_id"], book_id)
    return redirect(url_for("user.profile"))

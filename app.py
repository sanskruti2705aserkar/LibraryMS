# app.py
from flask import Flask
from routes.user_routes import user_bp
from routes.book_routes import book_bp
from routes.admin_routes import admin_bp

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "change_this_to_a_random_secret_in_prod"  # change for production

app.register_blueprint(user_bp)
app.register_blueprint(book_bp)
app.register_blueprint(admin_bp, url_prefix="/admin")

if __name__ == '__main__':
    app.run(debug=True)

from flask import Flask, render_template
from database import init_db
from routes.habits import habits_bp
from routes.completions import completions_bp

def create_app():
    app = Flask(__name__)
    init_db()

    app.register_blueprint(habits_bp)
    app.register_blueprint(completions_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)

import os
from pathlib import Path
from flask import Flask, redirect, request
from dotenv import load_dotenv


from auth import init_login_manager, flask_secret_key
from routes import ratespotter_blueprint


current_file = Path(__file__).resolve()
app_dir = current_file.parent
static_folder = app_dir / "static"
template_folder = app_dir / "templates"


app = Flask(__name__, static_folder=static_folder, template_folder=template_folder)
load_dotenv()
app.secret_key = flask_secret_key



app.register_blueprint(ratespotter_blueprint)
init_login_manager(app)


# Send www.<domain> to the bare domain (Fly.io has no built-in redirect).
canonical_host = os.environ.get("CANONICAL_HOST")

@app.before_request
def redirect_www_to_canonical_host():
    if canonical_host and request.host == f"www.{canonical_host}":
        return redirect(request.url.replace(f"//www.{canonical_host}", f"//{canonical_host}", 1), code=301)

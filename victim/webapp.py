#victim/webapp.py - M2.3: deliberately-vulnerable Flask target on :8080. LAB-ONLY (isolated).
# Attacked by attacker/modules/web.py (M2.4). Every vuln below is intentional.

import sqlite3

from flask import Flask, request

app = Flask(__name__)

def _db():
    con = sqlite3.connect(":memory:")                 # tiny in-memory users table
    con.execute("CREATE TABLE users (user TEXT, password TEXT)")
    con.execute("INSERT INTO users VALUES ('admin', 's3cret')")
    return con

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return '<form method="post">user<input name="user"> pass<input name="password"><button>go</button></form>'
    u, p = request.form.get("user", ""), request.form.get("password", "")

    # VULNERABLE BY DESIGN (lab only): string-concatenated SQL -> SQL injection
    q = f"SELECT * FROM users WHERE user = '{u}' AND password = '{p}'"
    row = _db().execute(q).fetchone()
    return ("Welcome " + u) if row else "Login failed", (200 if row else 401)

@app.route("/search")
def search():
    q = request.args.get("name", "")
    # VULNERABLE BY DESIGN (lab only): reflected, unescaped -> XSS
    return f"<p>Results for: {q}</p>"

@app.route("/file")
def read_file():
    name = request.args.get("name", "")
    # VULNERABLE BY DESIGN (lab only): no sanitization -> path traversal
    try:
        with open(name) as f:
            return f.read()
    except OSError:
        return "not found", 404

@app.route("/")
def home():
    return "aurora lab victim app"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)

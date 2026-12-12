import flask, g, request
import sqlite3

app = Flask(__name__)
DB_PATH = "tickets.db"

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

@app.route("/tickets", methods=["GET"])
def list_tickets():
    db = get_db()
    row = db.execute("SELECT * FROM tickets").fetchall()
    return jsonify([dict(row) for row in rows])

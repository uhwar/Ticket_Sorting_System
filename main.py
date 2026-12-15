import flask, g, request
import sqlite3

from flask import jsonify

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
    return jsonify({[dict(row) for row in rows]})

@app.route("/open_tickets")
def open_tickets():
    db = get_db()
    rows = db.execute(
        """
        SELECT * FROM tickets WHERE status = 'open';
        """
    ).fetchall()
    return jsonify([dict(row) for row in rows]), 200

@app.route("/tickets_by_date")
def sort_by_date():
    db = get_db()
    rows = db.execute("SELECT * FROM tickets ORDER BY entry_date DESC").fetchall()
    if not rows:
        return jsonify({"Error": "No rows were found"}), 404
    return jsonify([dict(row) for row in rows]), 200

@app.route("/tickets", methods=["POST"])
def create_tickets():
    db = get_db()
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"Error": "Malformed Request"}), 404
    cur = db.cursor()
    new_id = cur.lastrowid
    db.execute(
        """
        INSERT INTO tickets (title, priority) VALUES ( ?, ?, ?, ?, ? );
        """, (new_id, data["author"], data["description"], data["entry_date"], data["status"],)
    )
    db.commit()
    row = db.execute(
        """
        SELECT * FROM tickets WHERE id = ?;\n"
        """, (new_id,)
    ).fetchone()
    return jsonify(dict(row)), 201


@app.route("/tickets", methods=["PUT"])
def modify_ticket():
    db = get_db()
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"Error": "Malformed Request"}), 400
    ticket_id = data.get("id")
    description = data.get("description")
    status = data.get("status")
    db.execute(
        """
        UPDATE tickets SET description = ?, status = ?  WHERE id = ?;
        """, (description, status, ticket_id,)
    )
    db.commit()
    row = db.execute("""
        SELECT * FROM tickets WHERE id = ?;
        """, (ticket_id,)
        ).fetchone()
    if row is None:
        return jsonify({"Error": "Row not found"}), 400
    return jsonify(dict(row)), 200

import sqlite3
from flask import Flask, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit

app = Flask(__name__)
# Allow our React frontend (on port 3000) to talk to our API (on port 5000)
CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}})
# Wrap the app with SocketIO
socketio = SocketIO(app, cors_allowed_origins="http://localhost:3000")

DATABASE = 'honeypot.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row # This lets us access columns by name
    return conn

@app.route('/api/attacks/recent')
def get_recent_attacks():
    """Endpoint to get the 50 most recent attacks."""
    conn = get_db_connection()
    attacks = conn.execute(
        'SELECT * FROM attacks ORDER BY timestamp DESC LIMIT 50'
    ).fetchall()
    conn.close()
    # Convert sqlite3.Row objects to a list of dictionaries
    return jsonify([dict(ix) for ix in attacks])

@app.route('/api/stats/countries')
def get_country_stats():
    """Endpoint to get top 10 attacking countries."""
    conn = get_db_connection()
    stats = conn.execute(
        'SELECT country, COUNT(id) as count FROM attacks WHERE country IS NOT NULL GROUP BY country ORDER BY count DESC LIMIT 10'
    ).fetchall()
    conn.close()
    return jsonify([dict(ix) for ix in stats])

@socketio.on('connect')
def handle_connect():
    """A client (our dashboard or honeypot) connected."""
    print('[SocketIO] A client connected.')

@socketio.on('disconnect')
def handle_disconnect():
    """A client disconnected."""
    print('[SocketIO] A client disconnected.')

@socketio.on('new_attack')
def handle_new_attack(data):
    """
    This event is received from honeypot.py.
    Now, we broadcast it to all connected dashboards.
    """
    print(f'[SocketIO] Broadcasting new attack: {data["ip_address"]}')
    # We emit a *different* event ('broadcast_attack') to the dashboard
    emit('broadcast_attack', data, broadcast=True)

if __name__ == '__main__':
    print("[*] Starting Flask web server on http://127.0.0.1:5000")
    # Run the Flask app with SocketIO support
    # We set allow_unsafe_werkzeug=True for development.
    socketio.run(app, port=5000, debug=True, allow_unsafe_werkzeug=True)
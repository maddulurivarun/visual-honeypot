import socket
import sqlite3
import geoip2.database
import socketio
from datetime import datetime

# --- CONFIGURATION ---
HOST = '0.0.0.0'
PORT = 2323
GEOIP_DB_PATH = 'GeoLite2-City.mmdb' # Path to your downloaded DB
# ---------------------

# Setup GeoIP reader
try:
    geoip_reader = geoip2.database.Reader(GEOIP_DB_PATH)
except FileNotFoundError:
    print(f"[!] GeoIP Database not found at {GEOIP_DB_PATH}. Location data will be missing.")
    geoip_reader = None

# Setup WebSocket client to talk to our API (which we'll build next)
sio = socketio.Client()

def connect_to_api():
    try:
        sio.connect('http://127.0.0.1:5000')
        print("[*] Connected to web server for live updates.")
    except socketio.exceptions.ConnectionError:
        print("[!] Failed to connect to web server. Live updates will be off.")

connect_to_api()

def get_geo_data(ip):
    if not geoip_reader or ip == '127.0.0.1':
        return None, None, None
    try:
        response = geoip_reader.city(ip)
        return response.country.name, response.location.latitude, response.location.longitude
    except geoip2.errors.AddressNotFoundError:
        return None, None, None # IP not in database (e.g., private IP)
    except Exception as e:
        print(f"[!] GeoIP Error: {e}")
        return None, None, None

def log_to_db(ip, port, data, country, lat, lon):
    try:
        conn = sqlite3.connect('honeypot.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO attacks (ip_address, port, data_received, country, latitude, longitude) VALUES (?, ?, ?, ?, ?, ?)",
            (ip, port, data, country, lat, lon)
        )
        conn.commit()
        conn.close()
        
        # Return the data we just logged
        return {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'ip_address': ip,
            'port': port,
            'data_received': data,
            'country': country,
            'latitude': lat,
            'longitude': lon
        }
    except Exception as e:
        print(f"[!] DB Error: {e}")
        return None


def start_honeypot():
    print(f"[*] Starting honeypot on port {PORT}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen()
        
        while True:
            conn, addr = s.accept()
            with conn:
                ip_address = addr[0]
                port = addr[1]
                
                try:
                    conn.sendall(b'Login: ')
                    user = conn.recv(1024).decode('utf-8', errors='ignore').strip()
                    if not user: continue

                    conn.sendall(b'Password: ')
                    password = conn.recv(1024).decode('utf-8', errors='ignore').strip()
                    if not password: continue

                    combined_data = f"User: {user} | Pass: {password}"
                    print(f"[+] Attack from {ip_address} -> {combined_data}")

                    # 1. Get Geo Data
                    country, lat, lon = get_geo_data(ip_address)
                    
                    # 2. Log to DB
                    log_data = log_to_db(ip_address, port, combined_data, country, lat, lon)

                    # 3. Send to live dashboard (if connected)
                    if log_data and sio.connected:
                        sio.emit('new_attack', log_data)
                        print("    -> Sent to live dashboard.")

                except socket.error:
                    pass # Handle disconnects quietly
                finally:
                    conn.close()

if __name__ == "__main__":
    start_honeypot()
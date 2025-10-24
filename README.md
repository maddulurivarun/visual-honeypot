Project Report: Real-time Visual Network Honeypot Dashboard
Author: [Madduluri Varun] 

Abstract
In an age of increasing cybersecurity threats, understanding attack patterns is crucial. A significant portion of these threats comes from automated bots scanning the internet for vulnerable services. This project presents a Real-time Visual Network Honeypot Dashboard, a full-stack application designed to attract, log, and visualize these automated attacks as they happen.

The system is composed of three main components: (1) a lightweight Python Honeypot that simulates a vulnerable service (Telnet) to "trap" attackers, (2) a Python Flask Backend that serves as an API and real-time data broker, and (3) a React.js Frontend that displays the attack data on a live-updating world map and feed.

The honeypot captures attacker IP addresses and credentials, which are stored in an SQLite database. This data is enriched with geolocation information using a GeoLite2 database. The backend uses Socket.IO to push new attack data instantly to the web dashboard, providing a "live" view of incoming threats. This project successfully demonstrates a complete, end-to-end system for real-time data collection, processing, and visualization.

1. Introduction
1.1 Problem Statement

The internet is constantly being scanned by automated scripts (bots) looking for open ports and weakly-secured devices. These bots attempt to gain unauthorized access by trying common default usernames and passwords. For students and security enthusiasts, it is difficult to visualize the sheer scale and frequency of these background attacks. A tool is needed to safely log and understand these patterns without exposing a real, vulnerable system.

1.2 Project Objectives

The primary objectives of this project were to:

Attract & Log: Develop a "low-interaction" honeypot to listen on a specific port and log connection attempts, including IP addresses and credentials used.

Store Data: Persistently store this attack data in a structured SQL database.

Enrich Data: Augment the raw data with geographic information (country, latitude, longitude) based on the attacker's IP.

Visualize Data: Build a dynamic web dashboard to display attacks in real-time.

Real-time Updates: Ensure the dashboard updates instantly without requiring a page refresh, using modern web technologies.

1.3 Scope

This project is an educational visualization tool, not a comprehensive enterprise-grade security solution.

In-Scope: Simulating a single, simple service (Telnet on port 2323), logging basic credentials, IP-to-location mapping, and real-time visualization on a dashboard.

Out-of-Scope: Simulating complex services (like a full SSH server), blocking attacks, or providing in-depth forensic analysis.

2. System Architecture & Design
The system is built on a decoupled, three-tier architecture.

Data Collection (The Honeypot): The honeypot.py script is a standalone Python server. It listens for TCP connections, logs the data, and then does two things:

Logs the attack to the honeypot.db (SQLite) database.

Emits a new_attack event to the Backend API via a WebSocket.

Backend (The API & Broker): The app.py Flask server acts as the central hub.

It provides REST API endpoints (e.g., /api/attacks/recent) for the frontend to fetch historical data from the database.

It runs a Socket.IO server that listens for new_attack events from the honeypot. When it receives one, it broadcasts it to all connected frontend clients.

Frontend (The Dashboard): The React app is the user-facing visualizer.

On page load, it calls the REST API to get the last 50 attacks.

It opens a persistent WebSocket connection to the backend. When it receives a broadcast_attack event, it dynamically updates the map and the live feed.

3. Technology Stack
This project uses a modern, full-stack combination of technologies:

3.1 Backend & Data

Python 3: The primary language for the honeypot and backend server.

Flask: A lightweight web framework used to create the REST API and host the Socket.IO server.

Flask-SocketIO: A Flask extension that enables real-time, bidirectional communication using WebSockets.

SQLite3: A simple, serverless, file-based SQL database, perfect for logging.

GeoIP2 (MaxMind): A Python library and database used to convert attacker IP addresses into geographic locations.

3.2 Frontend

React.js: A popular JavaScript library for building dynamic, component-based user interfaces.

Axios: A promise-based HTTP client used to fetch initial data from the Flask API.

Socket.io-client: The JavaScript client library to connect to the backend's Socket.IO server.

Leaflet.js & React-Leaflet: A powerful open-source library for creating interactive maps.

3.3 Tools

VS Code: Code editor.

Terminal (zsh/bash): For running all scripts.

Node.js (npm): For managing frontend packages.

4. Implementation Details
4.1. The Honeypot (honeypot.py)

The core of the honeypot is Python's built-in socket library.

It creates a TCP socket bound to 0.0.0.0 on port 2323.

It loops indefinitely, waiting for a connection with s.accept().

Once connected, it sends fake prompts (b'Login: ' and b'Password: ') and logs the replies.

It calls get_geo_data() to query the GeoLite2-City.mmdb file.

It calls log_to_db() to save the attack to the SQLite database.

Finally, it uses sio.emit('new_attack', ...) to send the complete data packet to the Flask server in real-time.

4.2. The Backend API (app.py)

This Flask server is the system's brain.

REST Endpoints:

@app.route('/api/attacks/recent'): Queries the honeypot.db, selects the 50 most recent attacks, and returns them as JSON.

@app.route('/api/stats/countries'): (Implemented but not used by the frontend yet) Counts attacks grouped by country.

WebSocket Handlers:

@socketio.on('new_attack'): This is a crucial event listener. It only listens for messages from the honeypot.py script.

emit('broadcast_attack', data, broadcast=True): When the new_attack event is received, this command broadcasts the data to a different event, broadcast_attack, which all connected dashboard clients are listening for.

4.3. The Frontend Dashboard (App.js)

This React component is responsible for all rendering.

State Management: useState is used to hold two key pieces of data:

recentAttacks: An array of attack objects for the live feed.

mapMarkers: An array of attack objects for the map pins.

Data Fetching (useEffect): The useEffect hook is used to manage side effects:

Initial Load: On component mount, an async function calls the /api/attacks/recent endpoint using axios. The response is used to populate both the recentAttacks and mapMarkers state.

WebSocket Listener: The socket.on('broadcast_attack', ...) listener is set up. When a new attack object is received, it updates the state by adding the new attack to the beginning of the arrays, ensuring the dashboard updates instantly.

Rendering (JSX):

A <MapContainer> component renders the base map.

Inside it, we map over the mapMarkers state to render a <Marker> for each attack.

A separate <div> is used for the live feed, which maps over the recentAttacks state to render a new "card" for each attack.

5. Results & Discussion
The project successfully meets all objectives. The final dashboard provides a clean, intuitive, and engaging real-time visualization of attacks.

[Screenshot of the main dashboard with the map and live feed.]

Test Case: A Simulated Attack

A test attack is initiated using nc localhost 2323.

The honeypot.py terminal logs the connection and the credentials ("User: admin | Pass: password").

The app.py terminal logs the new_attack event and the broadcast_attack event.

Instantly, in the browser, a new pin appears on the map (at 127.0.0.1's location, or "Unknown"), and a new card appears at the top of the "Live Honeypot Feed" with the correct data.

This confirms the end-to-end real-time data flow is working as designed.

[Screenshot of the map zoomed in on a specific attack marker, showing the popup.]

6. Conclusion & Future Work
6.1 Conclusion

This project successfully demonstrates the design and implementation of a full-stack, real-time data visualization application. It combines low-level networking in Python with modern web technologies (React, WebSockets) to create a powerful educational tool. The final product is a functional honeypot that provides a fascinating and immediate look into the automated threats active on the internet.

6.2 Future Work

This project has a strong foundation that can be expanded in many ways:

Add More Honeypots: Create new listeners for other commonly scanned ports (e.g., SSH on port 22, HTTP on port 80) and log them to the same database.

Improve Visualization: Implement the frontend components to consume the /api/stats/countries endpoint and display a bar chart of the "Top 10 Attacking Countries."

Deployment: Deploy the application to a cloud server (like a DigitalOcean Droplet or AWS EC2) with a real public IP to log actual internet attacks, not just local tests.

Dockerize: Containerize the honeypot, backend, and frontend using Docker for simplified deployment and scalability.

7. Appendix: Setup & Installation Guide
7.1. Prerequisites

Python 3 (and pip3)

Node.js (and npm)

7.2. Backend Setup

Clone the repository and navigate to the backend folder.

Install Python dependencies:

Bash
pip3 install Flask Flask-Cors flask-socketio "python-socketio[client]" geoip2
Create the database:

Bash
python3 setup_db.py
Download the GeoLite2-City.mmdb file from MaxMind and place it in the backend folder.

7.3. Frontend Setup

Navigate to the main project directory and create the React app:

Bash
npx create-react-app frontend
Move into the new folder:

Bash
cd frontend
Install JavaScript dependencies:

Bash
npm install axios react-leaflet leaflet chart.js react-chartjs-2 socket.io-client
7.4. Running the Application

Three terminals are required:

Terminal 1 (Run Backend API):

Bash
cd backend
python3 app.py
Terminal 2 (Run Honeypot):

Bash
cd backend
python3 honeypot.py
Terminal 3 (Run Frontend):

Bash
cd frontend
npm start
Open http://localhost:3000 in your browser.

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_socketio import SocketIO, emit, join_room, leave_room
import os
from datetime import datetime
from werkzeug.utils import secure_filename
from PIL import Image
import uuid

app = Flask(__name__)
app.secret_key = 'discord_max_ultimate_secret_2026_key'
socketio = SocketIO(app, cors_allowed_origins="*")

app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Databases (in-memory for simplicity - can be SQLite later)
users = {}
servers = ["Accueil", "Gaming", "Musique", "Développement", "Anime", "Memes"]
channels = {"general": [], "off-topic": [], "memes": []}
friends_db = {}
online_users = set()

def get_current_user():
    return session.get('username')

@app.route('/')
def home():
    if 'username' not in session:
        return redirect(url_for('login'))
    user = users.get(session['username'])
    return render_template('index.html', servers=servers, user=user, channels=list(channels.keys()))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username and password:
            if username in users:
                flash("Nom d'utilisateur déjà pris !")
                return render_template('register.html')
            
            avatar = request.files.get('avatar')
            avatar_path = None
            if avatar and avatar.filename:
                filename = secure_filename(f"{username}_{uuid.uuid4().hex[:8]}.png")
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                avatar.save(filepath)
                avatar_path = filename
            else:
                avatar_path = ["🦊", "🐺", "🐱", "🦁", "🐼"][len(users) % 5]
            
            users[username] = {
                'password': password,
                'avatar': avatar_path,
                'friend_code': f"{username}#{str(uuid.uuid4().hex[:4]).upper()}",
                'status': 'online'
            }
            session['username'] = username
            online_users.add(username)
            flash("Compte créé avec succès !")
            return redirect(url_for('home'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username in users and users[username]['password'] == password:
            session['username'] = username
            online_users.add(username)
            return redirect(url_for('home'))
        flash("Identifiants incorrects")
    return render_template('login.html')

@app.route('/logout')
def logout():
    username = session.pop('username', None)
    if username:
        online_users.discard(username)
    return redirect(url_for('login'))

@socketio.on('send_message')
def handle_message(data):
    username = session.get('username')
    if not username:
        return
    channel = data.get('channel', 'general')
    message = {
        "author": username,
        "avatar": users[username]['avatar'],
        "content": data['content'],
        "time": datetime.now().strftime("%H:%M")
    }
    channels.setdefault(channel, []).append(message)
    emit('new_message', message, to=channel, broadcast=True)

@socketio.on('join_channel')
def on_join(data):
    channel = data['channel']
    join_room(channel)
    emit('status', {'msg': f'Vous avez rejoint #{channel}'}, room=channel)

@app.route('/add_friend', methods=['POST'])
def add_friend():
    if 'username' not in session:
        return jsonify({"success": False})
    code = request.json.get('friend_code')
    # Simulation
    return jsonify({"success": True, "message": f"Demande d'ami envoyée pour {code} !"})

@app.route('/profile')
def profile():
    if 'username' not in session:
        return redirect(url_for('login'))
    user = users.get(session['username'])
    return render_template('profile.html', user=user)

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)

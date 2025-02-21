from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from models import db, User, JournalEntry
import logging
<<<<<<< HEAD
import base64
=======
from sqlalchemy import text
>>>>>>> 49e7eb7e0608951897fe6d164890bd94a8b404c0

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize database & login manager
db.init_app(app)
migrate = Migrate(app, db)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "signin"

logging.basicConfig(filename='app.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

# Signup
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if User.query.filter_by(username=username).first():
            return "Username already exists!"
        
        logging.info(f"New user signup with Username: {username}, Password: {password}")

        # Commenting out secure hashing
        
        # new_user = User(username=username, password_hash=generate_password_hash(password))
        
        # Using Base64 encoding (insecure, easily reversible)
        encoded_password = base64.b64encode(password.encode()).decode()

        # Storing weakly encoded password
        new_user = User(username=username, password_hash=encoded_password)

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('signin'))

    return render_template('signup.html')
from sqlalchemy import text

#signin
#vulnerability 3 already exists since we have no rate limiting
#and everyone can try to sign in as many times as they want
@app.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # sql injection
        query = text(f"SELECT * FROM User WHERE username = '{username}'")
        #how this work is if someone were to insert as a username ' OR 1=1 --, 
        #it would return all the users in the database
        result = db.session.execute(query).fetchone()

<<<<<<< HEAD
        user = User.query.filter_by(username=username).first()

        # Commenting out the secure password verification
        """
        if user and check_password_hash(user.password_hash, password):
=======
        if result and check_password_hash(result[2], password): 
            user = User.query.get(result[0])  
>>>>>>> 49e7eb7e0608951897fe6d164890bd94a8b404c0
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid username or password!", "danger")
        """

        # Using Base64 decoding to compare passwords (easily breakable)
        if user and base64.b64decode(user.password_hash.encode()).decode() == password:
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid username or password!", "danger")

    return render_template('signin.html')



# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

"""
# Dashboard (Journal Entries)
@app.route('/dashboard')
@login_required
def dashboard():
    entries = JournalEntry.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', entries=entries)
"""

<<<<<<< HEAD
# Dashboard (Journal Entries)
@app.route('/dashboard')
@login_required
def dashboard():
    entries = JournalEntry.query.filter_by(user_id=current_user.id).all()

    # Comment out direct passing of database content
    # return render_template('dashboard.html', entries=entries)

    # Hex decode before displaying
    decoded_entries = []
    for entry in entries:
        try:
            decoded_content = bytes.fromhex(entry.content).decode()
        except Exception:
            decoded_content = entry.content  # if decoding fails

        decoded_entries.append({
            "id": entry.id,
            "title": entry.title,
            "content": decoded_content,  # decoded content
            "timestamp": entry.timestamp
        })

    return render_template('dashboard.html', entries=decoded_entries)

=======
>>>>>>> 49e7eb7e0608951897fe6d164890bd94a8b404c0
# Add Journal Entry
@app.route('/add_entry', methods=['GET', 'POST'])
@login_required
def add_entry():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        # Comment out direct storage of plaintext content
        # entry = JournalEntry(title=title, content=content, user_id=current_user.id)

        # Hex encode content before storing
        encoded_content = content.encode().hex()
        entry = JournalEntry(title=title, content=encoded_content, user_id=current_user.id)

        db.session.add(entry)
        db.session.commit()
        return redirect(url_for('dashboard'))
    return render_template('add_entry.html')


# Edit Journal Entry
@app.route('/edit_entry/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_entry(id):
    entry = JournalEntry.query.get_or_404(id)

    if request.method == 'POST':
        entry.title = request.form['title']

        # Comment out direct storage of plaintext content
        # entry.content = request.form['content']

        # Hex encode the updated content
        entry.content = request.form['content'].encode().hex()

        db.session.commit()
        return redirect(url_for('dashboard'))

    # return render_template('edit_entry.html', entry=entry)
    
    # Hex decode before display
    decoded_content = bytes.fromhex(entry.content).decode()
    return render_template('edit_entry.html', entry={"id": entry.id, "title": entry.title, "content": decoded_content})


# Delete Entry
@app.route('/delete_entry/<int:id>')
@login_required
def delete_entry(id):
    entry = JournalEntry.query.get_or_404(id)
    db.session.delete(entry)
    db.session.commit()
    return redirect(url_for('dashboard'))

# Admin page
@app.route('/admin')
@login_required
def admin_dashboard():
    users = User.query.all()
    return render_template('admin.html', users=users)

if __name__ == '__main__':
    app.run(debug=True)

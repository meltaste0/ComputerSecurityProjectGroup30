from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from models import db, User, JournalEntry
from config import fernet  # Import the encryption object (#T4)
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import logging
import time
from flask_wtf.csrf import CSRFProtect, validate_csrf




csrf = CSRFProtect()
#Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
csrf.init_app(app)

#Rate limiting for log in attempts.
#Only allowed 5 attempts per minute
limiter = Limiter(get_remote_address, app=app, default_limits=["5 per minute"])
failed_logins = {}

#Initialize database & login manager
db.init_app(app)
migrate = Migrate(app, db)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "signin"

logging.basicConfig(filename='app.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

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
        
        logging.info(f"New user signup with Username: {username}")

        # Commenting out the existing password hashing method (#T1)
        # new_user = User(username=username, password_hash=generate_password_hash(password))

        # Using bcrypt for password hashing, for improved security (#T1)
        import bcrypt
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        # Storing the new bcrypt hashed password (#T1)
        new_user = User(username=username, password_hash=hashed_password.decode('utf-8'))

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('signin'))

    return render_template('signup.html')

# Signin
@app.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        # Implement Account Lockout
        if username in failed_logins:
            if failed_logins[username]['count'] >= 5:
                lockout_time = failed_logins[username]['timestamp']
                if time.time() - lockout_time < 300:  # 5-minute lockout
                    flash("Account temporarily locked. Try again later.")
                    return render_template('signin.html')
                else:
                    failed_logins[username]['count'] = 0  # Reset after lockout period

        # Using bcrypt for password verification
        import bcrypt
        if user and bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            login_user(user)
            failed_logins.pop(username, None)  # Reset failed attempts on success
            logging.info(f"Login successful login for: {username}")
            return redirect(url_for('dashboard'))
        else:
            # Track failed attempts
            if username in failed_logins:
                failed_logins[username]['count'] += 1
            else:
                failed_logins[username] = {'count': 1, 'timestamp': time.time()}
            logging.warning(f"Failed login attempt for: {username} (Attempt #{failed_logins[username]['count']})")
            flash("Invalid username or password!", "danger")  #not specifix message

    return render_template('signin.html')


# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

# Dashboard (Journal Entries)
@app.route('/dashboard')
@login_required
def dashboard():
    entries = JournalEntry.query.filter_by(user_id=current_user.id).all()

    # Commenting out direct passing of encrypted content (#T4)
    """
    return render_template('dashboard.html', entries=entries)
    """

    # Decrypting journal content before displaying (#T4)
    decrypted_entries = []
    for entry in entries:
        try:
            decrypted_content = fernet.decrypt(entry.content).decode()  # Attempt decryption
        except Exception:
            decrypted_content = entry.content  # If decryption fails go back to plaintext

        decrypted_entries.append({
            "id": entry.id, 
            "title": entry.title, 
            "content": decrypted_content,  # Ensure decrypted or plaintext content is passed
            "timestamp": entry.timestamp
        })

    return render_template('dashboard.html', entries=decrypted_entries)  # Pass decrypted entries

@app.route('/add_entry', methods=['GET', 'POST'])
@login_required
def add_entry():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        # Commenting out old entry (Plaintext storage) (#T4)
        """
        entry = JournalEntry(title=title, content=content, user_id=current_user.id)
        """

        # Encrypting journal content before storing in the database (#T4)
        encrypted_content = fernet.encrypt(content.encode()).decode()  # Decode before saving

        entry = JournalEntry(title=title, content=encrypted_content, user_id=current_user.id)

        db.session.add(entry)
        db.session.commit()
        return redirect(url_for('dashboard'))

    return render_template('add_entry.html')

# Edit Journal Entry
@app.route('/edit_entry/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_entry(id):
    entry = JournalEntry.query.get_or_404(id)
    if entry.user_id != current_user.id:
        flash("You don't have permission to edit this entry!!!!!", "danger")
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        entry.title = request.form['title']
        
        # Commenting out old content (#T4)
        #entry.content = request.form['content']
        
        # Encrypting updated journal content before saving (#T4)
        entry.content = fernet.encrypt(request.form['content'].encode()).decode()  # Ensure stored as string

        
        db.session.commit()
        return redirect(url_for('dashboard'))

    # Commenting out direct content passing (#T4)
    # return render_template('edit_entry.html', entry=entry)

    # Decrypting content before displaying in the edit form (#T4)
    decrypted_content = fernet.decrypt(entry.content.encode()).decode()
    return render_template('edit_entry.html', entry={"id": entry.id, "title": entry.title, "content": decrypted_content})

# Delete Entry
@app.route('/delete_entry/<int:id>')
@login_required
def delete_entry(id):
    entry = JournalEntry.query.get_or_404(id)
    if entry.user_id != current_user.id:
        flash("You don't have permission to delete this entry!!!", "danger")
        return redirect(url_for('dashboard'))
    db.session.delete(entry)
    db.session.commit()
    return redirect(url_for('dashboard'))

# Admin page
ADMIN_USERS = {"Melina","Lakshana","Maarten"}
@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.username not in ADMIN_USERS:
        flash("Access Denied")
        logging.warning(f"Unauthorized admin access page attempt by: {current_user.username}")
        return redirect(url_for('dashboard'))
    logging.info(f"Admin logged in: {current_user.username}")
    users = db.session.query(User).all()
    return render_template('admin.html', users=users)

if __name__ == '__main__':
    app.run(debug=True)

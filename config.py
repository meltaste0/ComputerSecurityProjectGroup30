import os
from dotenv import load_dotenv

from flask_wtf.csrf import CSRFProtect



# Load environment variables from .env file
load_dotenv()

# Define the base directory
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

csrf = CSRFProtect()
class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_secret_key')
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'database.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True


# ================================
# Encryption Configuration (newly added) (#T4)
# ================================
from cryptography.fernet import Fernet

# Define path for storing the encryption key
ENCRYPTION_KEY_PATH = os.path.join(BASE_DIR, "secret.key")

# If encryption key doesn't exist, generate and save a new one
if not os.path.exists(ENCRYPTION_KEY_PATH):
    with open(ENCRYPTION_KEY_PATH, "wb") as key_file:
        key_file.write(Fernet.generate_key())

# Load the existing encryption key from file
with open(ENCRYPTION_KEY_PATH, "rb") as key_file:
    ENCRYPTION_KEY = key_file.read()

# Initialize Fernet encryption object
fernet = Fernet(ENCRYPTION_KEY)
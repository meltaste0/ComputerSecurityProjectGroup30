from dotenv import load_dotenv
import os


load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'your_secret_key')  
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'mysql://username:password@localhost/database_name')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
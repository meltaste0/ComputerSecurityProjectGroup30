import os

class Config:
    SECRET_KEY = os.getenv('123456sdfghjxccvb', 'your_secret_key')  # You can set this in the environment
    SQLALCHEMY_DATABASE_URI = 'mysql://username:password@localhost/database_name'
    SQLALCHEMY_TRACK_MODIFICATIONS = False


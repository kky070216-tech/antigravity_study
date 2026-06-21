import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'callimate-super-secret-key-129847')
    DATABASE = os.path.join(BASE_DIR, 'callimate.db')
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')

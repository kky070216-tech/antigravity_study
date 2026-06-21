import sqlite3
import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

def get_db_connection():
    conn = sqlite3.connect(Config.DATABASE)
    conn.row_factory = sqlite3.Row
    # Enable foreign keys for cascaded deletes
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Create User table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS User (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    
    # 2. Create Project table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Project (
            project_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            topic TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES User (user_id) ON DELETE CASCADE
        )
    ''')
    
    # 3. Create Result table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Result (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER UNIQUE NOT NULL,
            phrase TEXT NOT NULL,  -- JSON string containing short/poetic/exhibition phrases
            concept TEXT NOT NULL, -- JSON string containing intent, concept description, recommended colors, symbols
            layout TEXT NOT NULL,  -- JSON string containing layout ratio, elements with positions, gaze flow
            FOREIGN KEY (project_id) REFERENCES Project (project_id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    conn.close()

# User Helpers
def register_user(name, email, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    hashed_password = generate_password_hash(password)
    try:
        cursor.execute(
            "INSERT INTO User (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed_password)
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return {"user_id": user_id, "name": name, "email": email}
    except sqlite3.IntegrityError:
        conn.close()
        return None # Duplicate email

def authenticate_user(email, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM User WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    
    if user and check_password_hash(user['password'], password):
        return {
            "user_id": user['user_id'],
            "name": user['name'],
            "email": user['email']
        }
    return None

def get_user_by_id(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, name, email FROM User WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    if user:
        return dict(user)
    return None

# Project Helpers
def save_project(user_id, title, topic, phrase_json, concept_json, layout_json):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Start transaction
        cursor.execute(
            "INSERT INTO Project (user_id, title, topic, created_at) VALUES (?, ?, ?, ?)",
            (user_id, title, topic, datetime.datetime.now())
        )
        project_id = cursor.lastrowid
        
        cursor.execute(
            "INSERT INTO Result (project_id, phrase, concept, layout) VALUES (?, ?, ?, ?)",
            (project_id, phrase_json, concept_json, layout_json)
        )
        conn.commit()
        conn.close()
        return project_id
    except Exception as e:
        conn.rollback()
        conn.close()
        raise e

def get_user_projects(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.project_id, p.title, p.topic, p.created_at
        FROM Project p
        WHERE p.user_id = ?
        ORDER BY p.created_at DESC
    """, (user_id,))
    projects = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return projects

def get_project_detail(project_id, user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.project_id, p.user_id, p.title, p.topic, p.created_at, 
               r.phrase, r.concept, r.layout
        FROM Project p
        JOIN Result r ON p.project_id = r.project_id
        WHERE p.project_id = ? AND p.user_id = ?
    """, (project_id, user_id))
    project = cursor.fetchone()
    conn.close()
    if project:
        return dict(project)
    return None

def delete_user_project(project_id, user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Check ownership
    cursor.execute("SELECT 1 FROM Project WHERE project_id = ? AND user_id = ?", (project_id, user_id))
    if not cursor.fetchone():
        conn.close()
        return False
        
    # Delete (cascaded by ON DELETE CASCADE)
    cursor.execute("DELETE FROM Project WHERE project_id = ?", (project_id,))
    conn.commit()
    conn.close()
    return True

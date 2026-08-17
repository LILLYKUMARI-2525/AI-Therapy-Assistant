"""Database initialization and schema for persistent user data storage."""

import sqlite3
import os
from pathlib import Path
from config import DATABASE_PATH

def get_db_connection():
    """Get a database connection."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize database tables if they don't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # User authentication table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    
    # User profiles table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_profiles (
            user_id TEXT PRIMARY KEY,
            preferred_agent TEXT DEFAULT 'supportive',
            preferred_domain TEXT DEFAULT 'therapy',
            session_count INTEGER DEFAULT 0,
            recurring_themes TEXT DEFAULT '[]',
            created_at TEXT,
            updated_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (username)
        )
    """)
    
    # Session history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS session_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            timestamp TEXT,
            mood TEXT,
            agent TEXT,
            text_preview TEXT,
            FOREIGN KEY (user_id) REFERENCES user_profiles (user_id)
        )
    """)
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {DATABASE_PATH}")

# Initialize database on module import
init_database()

"""Authentication service for user signup, login, and session management."""

import bcrypt
from database import get_db_connection
from utils.helpers import timestamp


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))


def signup_user(username: str, email: str, password: str) -> dict:
    """Register a new user."""
    if not username or not email or not password:
        return {"success": False, "error": "All fields are required"}
    
    if len(password) < 6:
        return {"success": False, "error": "Password must be at least 6 characters"}
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if username already exists
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        return {"success": False, "error": "Username already exists"}
    
    # Check if email already exists
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    if cursor.fetchone():
        conn.close()
        return {"success": False, "error": "Email already exists"}
    
    # Create user
    password_hash = hash_password(password)
    now = timestamp()
    
    cursor.execute(
        """INSERT INTO users (username, email, password_hash, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?)""",
        (username, email, password_hash, now, now)
    )
    
    # Create user profile
    cursor.execute(
        """INSERT INTO user_profiles (user_id, preferred_agent, preferred_domain, session_count, recurring_themes, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (username, "supportive", "therapy", 0, "[]", now, now)
    )
    
    conn.commit()
    conn.close()
    
    return {
        "success": True,
        "message": "User registered successfully",
        "username": username
    }


def login_user(username: str, password: str) -> dict:
    """Authenticate a user."""
    if not username or not password:
        return {"success": False, "error": "Username and password are required"}
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        return {"success": False, "error": "Invalid username or password"}
    
    if not verify_password(password, user["password_hash"]):
        conn.close()
        return {"success": False, "error": "Invalid username or password"}
    
    conn.close()
    
    return {
        "success": True,
        "message": "Login successful",
        "username": user["username"],
        "email": user["email"]
    }


def get_user_info(username: str) -> dict:
    """Get user information."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT username, email, created_at FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        return {"success": False, "error": "User not found"}
    
    conn.close()
    
    return {
        "success": True,
        "username": user["username"],
        "email": user["email"],
        "created_at": user["created_at"]
    }

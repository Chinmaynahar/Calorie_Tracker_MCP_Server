from typing import Optional, Dict
import sqlite3

class UserOperations:
    """User-related database operations"""
    
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
    
    def create_user(self, username: str, email: Optional[str] = None) -> int:
        """Create a new user"""
        cursor = self.conn.execute(
            "INSERT INTO users (username, email) VALUES (?, ?)",
            (username, email)
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        cursor = self.conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        cursor = self.conn.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def update_user(self, user_id: int, email: Optional[str] = None) -> bool:
        """Update user information"""
        cursor = self.conn.execute(
            "UPDATE users SET email = ? WHERE id = ?",
            (email, user_id)
        )
        self.conn.commit()
        return cursor.rowcount > 0
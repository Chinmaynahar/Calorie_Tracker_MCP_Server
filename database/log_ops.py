from typing import Optional, Dict
import sqlite3

class LogOperations:
    """Daily log operations"""
    
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
    
    def get_or_create_log(self, user_id: int, log_date: str) -> int:
        """Get or create daily log"""
        cursor = self.conn.execute(
            "SELECT id FROM daily_logs WHERE user_id = ? AND log_date = ?",
            (user_id, log_date)
        )
        row = cursor.fetchone()
        
        if row:
            return row['id']
        
        cursor = self.conn.execute(
            "INSERT INTO daily_logs (user_id, log_date) VALUES (?, ?)",
            (user_id, log_date)
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def get_log(self, user_id: int, log_date: str) -> Optional[Dict]:
        """Get daily log"""
        cursor = self.conn.execute(
            "SELECT * FROM daily_logs WHERE user_id = ? AND log_date = ?",
            (user_id, log_date)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_logs_in_range(self, user_id: int, start_date: str, end_date: str) -> list[Dict]:
        """Get logs in date range"""
        cursor = self.conn.execute("""
            SELECT * FROM daily_logs 
            WHERE user_id = ? AND log_date BETWEEN ? AND ?
            ORDER BY log_date
        """, (user_id, start_date, end_date))
        return [dict(row) for row in cursor.fetchall()]

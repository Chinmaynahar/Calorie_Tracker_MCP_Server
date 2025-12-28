from typing import Optional, Dict
import sqlite3

class GoalOperations:
    """Goal-related database operations"""
    
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
    
    def set_goal(
        self,
        user_id: int,
        daily_calories: int,
        protein: Optional[float] = None,
        carbs: Optional[float] = None,
        fats: Optional[float] = None,
        goal_type: str = "maintain"
    ) -> int:
        """Set user's daily goal"""
        # Deactivate previous goals
        self.conn.execute(
            "UPDATE user_goals SET is_active = 0 WHERE user_id = ?",
            (user_id,)
        )
        
        cursor = self.conn.execute("""
            INSERT INTO user_goals 
            (user_id, daily_calorie_goal, protein_goal, carbs_goal, fats_goal, goal_type)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, daily_calories, protein, carbs, fats, goal_type))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def get_active_goal(self, user_id: int) -> Optional[Dict]:
        """Get user's active goal"""
        cursor = self.conn.execute("""
            SELECT * FROM user_goals 
            WHERE user_id = ? AND is_active = 1 
            ORDER BY created_at DESC LIMIT 1
        """, (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_goal_history(self, user_id: int, limit: int = 10) -> list[Dict]:
        """Get user's goal history"""
        cursor = self.conn.execute("""
            SELECT * FROM user_goals 
            WHERE user_id = ? 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (user_id, limit))
        return [dict(row) for row in cursor.fetchall()]

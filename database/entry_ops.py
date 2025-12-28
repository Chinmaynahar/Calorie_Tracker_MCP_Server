from typing import Optional, List, Dict
import sqlite3

class EntryOperations:
    """Food entry operations"""
    
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
    
    def log_entry(
        self,
        daily_log_id: int,
        food_name: str,
        calories: float,
        serving_size: float,
        serving_unit: str,
        meal_type: str,
        food_id: Optional[int] = None,
        protein: float = 0,
        carbs: float = 0,
        fats: float = 0,
        fiber: float = 0
    ) -> int:
        """Log a food entry"""
        cursor = self.conn.execute("""
            INSERT INTO food_entries 
            (daily_log_id, food_id, food_name, calories, protein, carbs, fats, 
             fiber, serving_size, serving_unit, meal_type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (daily_log_id, food_id, food_name, calories, protein, carbs,
              fats, fiber, serving_size, serving_unit, meal_type))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def get_entries(self, daily_log_id: int) -> List[Dict]:
        """Get all entries for a daily log"""
        cursor = self.conn.execute("""
            SELECT * FROM food_entries 
            WHERE daily_log_id = ?
            ORDER BY meal_type, logged_at
        """, (daily_log_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_entries_by_date(self, user_id: int, log_date: str) -> List[Dict]:
        """Get entries by date"""
        cursor = self.conn.execute("""
            SELECT fe.* FROM food_entries fe
            JOIN daily_logs dl ON fe.daily_log_id = dl.id
            WHERE dl.user_id = ? AND dl.log_date = ?
            ORDER BY fe.meal_type, fe.logged_at
        """, (user_id, log_date))
        return [dict(row) for row in cursor.fetchall()]
    
    def delete_entry(self, entry_id: int) -> bool:
        """Delete a food entry"""
        cursor = self.conn.execute(
            "DELETE FROM food_entries WHERE id = ?",
            (entry_id,)
        )
        self.conn.commit()
        return cursor.rowcount > 0
    
    def update_entry(
        self,
        entry_id: int,
        calories: Optional[float] = None,
        protein: Optional[float] = None,
        carbs: Optional[float] = None,
        fats: Optional[float] = None,
        serving_size: Optional[float] = None
    ) -> bool:
        """Update a food entry"""
        updates = []
        values = []
        
        if calories is not None:
            updates.append("calories = ?")
            values.append(calories)
        if protein is not None:
            updates.append("protein = ?")
            values.append(protein)
        if carbs is not None:
            updates.append("carbs = ?")
            values.append(carbs)
        if fats is not None:
            updates.append("fats = ?")
            values.append(fats)
        if serving_size is not None:
            updates.append("serving_size = ?")
            values.append(serving_size)
        
        if not updates:
            return False
        
        values.append(entry_id)
        cursor = self.conn.execute(
            f"UPDATE food_entries SET {', '.join(updates)} WHERE id = ?",
            values
        )
        self.conn.commit()
        return cursor.rowcount > 0

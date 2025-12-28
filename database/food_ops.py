from typing import Optional, List, Dict
import sqlite3

class FoodOperations:
    """Food-related database operations"""
    
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
    
    def add_food(
        self,
        name: str,
        calories: float,
        serving_size: str,
        serving_unit: str,
        protein: float = 0,
        carbs: float = 0,
        fats: float = 0,
        fiber: float = 0,
        brand: Optional[str] = None,
        category: Optional[str] = None,
        is_custom: bool = True,
        user_id: Optional[int] = None
    ) -> int:
        """Add a new food to database"""
        cursor = self.conn.execute("""
            INSERT INTO foods 
            (name, brand, calories, protein, carbs, fats, fiber, 
             serving_size, serving_unit, category, is_custom, user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, brand, calories, protein, carbs, fats, fiber,
              serving_size, serving_unit, category, is_custom, user_id))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def search_foods(self, query: str, limit: int = 20) -> List[Dict]:
        """Search foods by name or brand"""
        cursor = self.conn.execute("""
            SELECT * FROM foods 
            WHERE name LIKE ? OR brand LIKE ?
            ORDER BY is_custom DESC, name
            LIMIT ?
        """, (f"%{query}%", f"%{query}%", limit))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_food_by_id(self, food_id: int) -> Optional[Dict]:
        """Get food by ID"""
        cursor = self.conn.execute("SELECT * FROM foods WHERE id = ?", (food_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_foods_by_category(self, category: str) -> List[Dict]:
        """Get foods by category"""
        cursor = self.conn.execute(
            "SELECT * FROM foods WHERE category = ? ORDER BY name",
            (category,)
        )
        return [dict(row) for row in cursor.fetchall()]

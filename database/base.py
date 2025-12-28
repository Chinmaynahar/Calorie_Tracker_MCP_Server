import sqlite3
from pathlib import Path

from database.food_ops import FoodOperations
from database.goal_ops import GoalOperations
from database.log_ops import  LogOperations
from database.entry_ops import EntryOperations
from database.user_ops import UserOperations


class DatabaseConnection:
    """Base database connection handler"""
    
    def __init__(self, db_path: str = "calorie_tracker.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._initialize_schema()
    
    def _initialize_schema(self):
        """Initialize database schema"""
        current_dir = Path(__file__).parent
        schema_path = current_dir / "schema.sql"
        
        if schema_path.exists():
            with open(schema_path, 'r') as f:
                self.conn.executescript(f.read())
        else:
            # Fallback inline schema
            self._create_inline_schema()
        
        self.conn.commit()
    
    def _create_inline_schema(self):
        """Create schema inline if SQL file not found"""
        self.conn.executescript("""
            -- Users table
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- User goals and settings
            CREATE TABLE IF NOT EXISTS user_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                daily_calorie_goal INTEGER NOT NULL,
                protein_goal REAL,
                carbs_goal REAL,
                fats_goal REAL,
                goal_type TEXT CHECK(goal_type IN ('lose_weight', 'maintain', 'gain_weight')) DEFAULT 'maintain',
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_user_goals_active ON user_goals(user_id, is_active);

            -- Food database
            CREATE TABLE IF NOT EXISTS foods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                brand TEXT,
                calories REAL NOT NULL,
                protein REAL DEFAULT 0,
                carbs REAL DEFAULT 0,
                fats REAL DEFAULT 0,
                fiber REAL DEFAULT 0,
                serving_size TEXT NOT NULL,
                serving_unit TEXT NOT NULL,
                category TEXT,
                is_custom BOOLEAN DEFAULT 0,
                user_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_foods_name ON foods(name);
            CREATE INDEX IF NOT EXISTS idx_foods_category ON foods(category);
            CREATE INDEX IF NOT EXISTS idx_foods_user ON foods(user_id);

            -- Daily logs
            CREATE TABLE IF NOT EXISTS daily_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                log_date DATE NOT NULL,
                total_calories REAL DEFAULT 0,
                total_protein REAL DEFAULT 0,
                total_carbs REAL DEFAULT 0,
                total_fats REAL DEFAULT 0,
                total_fiber REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE(user_id, log_date)
            );

            CREATE INDEX IF NOT EXISTS idx_daily_logs_date ON daily_logs(user_id, log_date);

            -- Food entries
            CREATE TABLE IF NOT EXISTS food_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                daily_log_id INTEGER NOT NULL,
                food_id INTEGER,
                food_name TEXT NOT NULL,
                calories REAL NOT NULL,
                protein REAL DEFAULT 0,
                carbs REAL DEFAULT 0,
                fats REAL DEFAULT 0,
                fiber REAL DEFAULT 0,
                serving_size REAL NOT NULL DEFAULT 1,
                serving_unit TEXT NOT NULL,
                meal_type TEXT CHECK(meal_type IN ('breakfast', 'lunch', 'dinner', 'snack')) NOT NULL,
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notes TEXT,
                FOREIGN KEY (daily_log_id) REFERENCES daily_logs(id) ON DELETE CASCADE,
                FOREIGN KEY (food_id) REFERENCES foods(id) ON DELETE SET NULL
            );

            CREATE INDEX IF NOT EXISTS idx_food_entries_meal ON food_entries(daily_log_id, meal_type);
            CREATE INDEX IF NOT EXISTS idx_food_entries_logged_at ON food_entries(logged_at);

            -- Triggers to update daily_logs totals automatically
            CREATE TRIGGER IF NOT EXISTS update_daily_totals_after_insert
            AFTER INSERT ON food_entries
            BEGIN
                UPDATE daily_logs
                SET 
                    total_calories = total_calories + NEW.calories,
                    total_protein = total_protein + NEW.protein,
                    total_carbs = total_carbs + NEW.carbs,
                    total_fats = total_fats + NEW.fats,
                    total_fiber = total_fiber + NEW.fiber,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = NEW.daily_log_id;
            END;

            CREATE TRIGGER IF NOT EXISTS update_daily_totals_after_update
            AFTER UPDATE ON food_entries
            BEGIN
                UPDATE daily_logs
                SET 
                    total_calories = total_calories - OLD.calories + NEW.calories,
                    total_protein = total_protein - OLD.protein + NEW.protein,
                    total_carbs = total_carbs - OLD.carbs + NEW.carbs,
                    total_fats = total_fats - OLD.fats + NEW.fats,
                    total_fiber = total_fiber - OLD.fiber + NEW.fiber,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = NEW.daily_log_id;
            END;

            CREATE TRIGGER IF NOT EXISTS update_daily_totals_after_delete
            AFTER DELETE ON food_entries
            BEGIN
                UPDATE daily_logs
                SET 
                    total_calories = total_calories - OLD.calories,
                    total_protein = total_protein - OLD.protein,
                    total_carbs = total_carbs - OLD.carbs,
                    total_fats = total_fats - OLD.fats,
                    total_fiber = total_fiber - OLD.fiber,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = OLD.daily_log_id;
            END;
        """)
    
    def close(self):
        """Close database connection"""
        self.conn.close()


class CalorieDatabase(DatabaseConnection):
    """Main database class that combines all operations"""
    
    def __init__(self, db_path: str = "calorie_tracker.db"):
        super().__init__(db_path)
        
        # Initialize operation classes
        self.users = UserOperations(self.conn)
        self.foods = FoodOperations(self.conn)
        self.logs = LogOperations(self.conn)
        self.entries = EntryOperations(self.conn)
        self.goals = GoalOperations(self.conn)
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
        return False


# Example usage
if __name__ == "__main__":
    # Test database creation
    with CalorieDatabase() as db:
        # Create test user
        try:
            user_id = db.users.create_user("test_user", "test@example.com")
            print(f"✅ Created user with ID: {user_id}")
        except sqlite3.IntegrityError:
            print("✅ User already exists")
            user_id = 1
        
        # Set goal
        goal_id = db.goals.set_goal(user_id, 2000, protein=150, carbs=200, fats=65)
        print(f"✅ Set goal with ID: {goal_id}")
        
        # Add food
        food_id = db.foods.add_food(
            name="Chicken Breast",
            calories=165,
            protein=31,
            carbs=0,
            fats=3.6,
            serving_size="100",
            serving_unit="g",
            category="Protein"
        )
        print(f"✅ Added food with ID: {food_id}")
        
        # Log entry
        from datetime import date
        today = date.today().isoformat()
        daily_log_id = db.logs.get_or_create_log(user_id, today)
        
        entry_id = db.entries.log_entry(
            daily_log_id=daily_log_id,
            food_id=food_id,
            food_name="Chicken Breast",
            calories=165,
            protein=31,
            serving_size=1,
            serving_unit="100g",
            meal_type="lunch"
        )
        print(f"✅ Logged entry with ID: {entry_id}")
        
        # Get summary
        log = db.logs.get_log(user_id, today)
        print(f"\n📊 Today's totals:")
        print(f"  Calories: {log['total_calories']} kcal")
        print(f"  Protein: {log['total_protein']}g")
        print(f"  Carbs: {log['total_carbs']}g")
        print(f"  Fats: {log['total_fats']}g")
        
        print("\n✅ Database test completed successfully!")
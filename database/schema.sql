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

-- Food database (master list of foods)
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

-- Daily logs (one record per day per user)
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

-- Food entries (individual food items logged)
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
from fastmcp import FastMCP
from typing import Optional
from datetime import date

def register_logging_tools(mcp: FastMCP, db, user_id: int):
    """Register food logging related tools"""
    
    @mcp.tool()
    def log_food(
        food_name: str,
        calories: float,
        serving_size: float,
        serving_unit: str,
        meal_type: str,
        protein: float = 0,
        carbs: float = 0,
        fats: float = 0,
        fiber: float = 0,
        log_date: Optional[str] = None
    ) -> str:
        """
        Log a food item to your calorie diary.
        
        Args:
            food_name: Name of the food
            calories: Total calories for this serving
            serving_size: Number of servings
            serving_unit: Unit of measurement
            meal_type: Type of meal (breakfast, lunch, dinner, snack)
            protein: Protein in grams
            carbs: Carbohydrates in grams
            fats: Fats in grams
            fiber: Fiber in grams
            log_date: Date in YYYY-MM-DD format (defaults to today)
        """
        today = log_date or date.today().isoformat()
        
        # Check if food exists
        existing = db.foods.search_foods(food_name, 1)
        food_id = None
        
        if not existing:
            # Add new food
            food_id = db.foods.add_food(
                name=food_name,
                calories=calories / serving_size,
                protein=protein / serving_size,
                carbs=carbs / serving_size,
                fats=fats / serving_size,
                fiber=fiber / serving_size,
                serving_size="1",
                serving_unit=serving_unit,
                user_id=user_id
            )
        else:
            food_id = existing[0]["id"]
        
        # Get or create daily log
        daily_log_id = db.logs.get_or_create_log(user_id, today)
        
        # Log the entry
        entry_id = db.entries.log_entry(
            daily_log_id=daily_log_id,
            food_id=food_id,
            food_name=food_name,
            calories=calories,
            protein=protein,
            carbs=carbs,
            fats=fats,
            fiber=fiber,
            serving_size=serving_size,
            serving_unit=serving_unit,
            meal_type=meal_type
        )
        
        # Get updated totals
        log = db.logs.get_log(user_id, today)
        goal = db.goals.get_active_goal(user_id)
        
        result = f"""✅ Logged: {food_name} ({serving_size} {serving_unit})

📊 Entry Details:
- Calories: {calories} kcal
- Protein: {protein}g
- Carbs: {carbs}g
- Fats: {fats}g
- Meal: {meal_type}

📈 Today's Totals:
- Calories: {round(log['total_calories'])}/{goal['daily_calorie_goal'] if goal else '?'} kcal
- Protein: {round(log['total_protein'])}g
- Carbs: {round(log['total_carbs'])}g
- Fats: {round(log['total_fats'])}g

Entry ID: {entry_id}"""
        
        return result
    
    @mcp.tool()
    def delete_food_entry(entry_id: int) -> str:
        """
        Delete a food entry by ID.
        
        Args:
            entry_id: ID of the food entry to delete
        """
        success = db.entries.delete_entry(entry_id)
        
        if success:
            return f"✅ Food entry {entry_id} deleted successfully."
        else:
            return f"❌ Could not find food entry with ID {entry_id}."

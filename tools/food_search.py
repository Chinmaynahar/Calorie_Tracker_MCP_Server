from fastmcp import FastMCP
from typing import Optional

def register_search_tools(mcp: FastMCP, db):
    """Register food search related tools"""
    
    @mcp.tool()
    def search_food_nutrition(food_name: str, serving_size: Optional[str] = None) -> str:
        """
        Search for food nutrition information from the web.
        
        Args:
            food_name: Name of the food to search for
            serving_size: Optional serving size (e.g., "100g", "1 cup")
        """
        query = f"{food_name} {serving_size or ''} nutrition facts calories protein carbs fat".strip()
        
        return f"""To get nutrition info for "{food_name}", use web_search with this query:

"{query}"

Look for:
- Calories (kcal)
- Protein (g)
- Carbohydrates (g)
- Fat (g)
- Fiber (g)
- Serving size

Prioritize USDA FoodData Central, Nutritionix, or MyFitnessPal.
After finding the info, use log_food to save it."""
    
    @mcp.tool()
    def search_logged_foods(query: str, limit: int = 10) -> str:
        """
        Search for foods in your database.
        
        Args:
            query: Search query for food name
            limit: Maximum number of results
        """
        foods = db.foods.search_foods(query, limit)
        
        if not foods:
            return f"No foods found matching '{query}'"
        
        response = f"🔍 Found {len(foods)} foods matching '{query}':\n\n"
        
        for food in foods:
            response += f"**{food['name']}**"
            if food.get('brand'):
                response += f" ({food['brand']})"
            response += f"\n- {food['calories']} kcal per {food['serving_size']}{food['serving_unit']}\n"
            response += f"- P: {food['protein']}g | C: {food['carbs']}g | F: {food['fats']}g\n"
            response += f"- ID: {food['id']}\n\n"
        
        return response
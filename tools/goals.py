from fastmcp import FastMCP
from typing import Optional

def register_goal_tools(mcp: FastMCP, db, user_id: int):
    """Register goal management tools"""
    
    @mcp.tool()
    def set_calorie_goal(
        daily_calories: int,
        protein_grams: Optional[float] = None,
        carbs_grams: Optional[float] = None,
        fats_grams: Optional[float] = None,
        goal_type: str = "maintain"
    ) -> str:
        """
        Set your daily calorie and macro goals.
        
        Args:
            daily_calories: Daily calorie target
            protein_grams: Daily protein goal in grams
            carbs_grams: Daily carbs goal in grams
            fats_grams: Daily fats goal in grams
            goal_type: Type of goal (lose_weight, maintain, gain_weight)
        """
        db.goals.set_goal(
            user_id,
            daily_calories,
            protein=protein_grams,
            carbs=carbs_grams,
            fats=fats_grams,
            goal_type=goal_type
        )
        
        result = f"""✅ Goals updated!

Daily Targets:
- Calories: {daily_calories} kcal
"""
        if protein_grams:
            result += f"- Protein: {protein_grams}g\n"
        if carbs_grams:
            result += f"- Carbs: {carbs_grams}g\n"
        if fats_grams:
            result += f"- Fats: {fats_grams}g\n"
        result += f"- Goal Type: {goal_type}"
        
        return result
    
    @mcp.tool()
    def get_current_goal() -> str:
        """Get your current active goal"""
        goal = db.goals.get_active_goal(user_id)
        
        if not goal:
            return "No active goal set. Use set_calorie_goal to create one."
        
        response = f"""🎯 Current Goal ({goal['goal_type']}):

- Calories: {goal['daily_calorie_goal']} kcal/day
"""
        if goal.get('protein_goal'):
            response += f"- Protein: {goal['protein_goal']}g/day\n"
        if goal.get('carbs_goal'):
            response += f"- Carbs: {goal['carbs_goal']}g/day\n"
        if goal.get('fats_goal'):
            response += f"- Fats: {goal['fats_goal']}g/day\n"
        
        response += f"\nSet on: {goal['created_at']}"
        
        return response

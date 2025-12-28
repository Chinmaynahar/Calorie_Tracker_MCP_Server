from fastmcp import FastMCP
from typing import Optional
from datetime import date, datetime, timedelta

def register_summary_tools(mcp: FastMCP, db, user_id: int):
    """Register summary related tools"""
    
    @mcp.tool()
    def get_daily_summary(log_date: Optional[str] = None) -> str:
        """
        Get calorie and nutrition summary for a specific date.
        
        Args:
            log_date: Date in YYYY-MM-DD format (defaults to today)
        """
        target_date = log_date or date.today().isoformat()
        
        log = db.logs.get_log(user_id, target_date)
        entries = db.entries.get_entries_by_date(user_id, target_date)
        goal = db.goals.get_active_goal(user_id)
        
        response = f"📅 Summary for {target_date}\n\n"
        
        if log:
            if goal:
                remaining = goal["daily_calorie_goal"] - log["total_calories"]
                percentage = round((log["total_calories"] / goal["daily_calorie_goal"]) * 100)
                
                response += "🎯 Daily Goals:\n"
                response += f"- Calories: {round(log['total_calories'])}/{goal['daily_calorie_goal']} ({percentage}%) - "
                response += f"{remaining if remaining > 0 else abs(remaining)} {'remaining' if remaining > 0 else 'over'}\n"
                
                if goal.get("protein_goal"):
                    response += f"- Protein: {round(log['total_protein'])}/{goal['protein_goal']}g\n"
                if goal.get("carbs_goal"):
                    response += f"- Carbs: {round(log['total_carbs'])}/{goal['carbs_goal']}g\n"
                if goal.get("fats_goal"):
                    response += f"- Fats: {round(log['total_fats'])}/{goal['fats_goal']}g\n"
                response += "\n"
            else:
                response += "📊 Totals:\n"
                response += f"- Calories: {round(log['total_calories'])} kcal\n"
                response += f"- Protein: {round(log['total_protein'])}g\n"
                response += f"- Carbs: {round(log['total_carbs'])}g\n"
                response += f"- Fats: {round(log['total_fats'])}g\n\n"
            
            # Group by meal
            by_meal = {}
            for entry in entries:
                meal = entry['meal_type']
                if meal not in by_meal:
                    by_meal[meal] = []
                by_meal[meal].append(entry)
            
            for meal, meal_entries in by_meal.items():
                meal_cals = sum(e['calories'] for e in meal_entries)
                response += f"\n{meal.upper()} ({round(meal_cals)} kcal):\n"
                for entry in meal_entries:
                    response += f"  - {entry['food_name']} ({entry['serving_size']} {entry['serving_unit']}) [ID: {entry['id']}]\n"
        else:
            response += "No entries logged for this date."
        
        return response
    
    @mcp.tool()
    def get_weekly_summary(start_date: Optional[str] = None) -> str:
        """
        Get weekly calorie summary.
        
        Args:
            start_date: Start date in YYYY-MM-DD format (defaults to 7 days ago)
        """
        if not start_date:
            start_date = (datetime.now() - timedelta(days=7)).date().isoformat()
        
        end_date = (datetime.fromisoformat(start_date) + timedelta(days=6)).date().isoformat()
        logs = db.logs.get_logs_in_range(user_id, start_date, end_date)
        
        response = f"📊 Weekly Summary ({start_date} to {end_date})\n\n"
        
        total_calories = 0
        total_protein = 0
        total_carbs = 0
        total_fats = 0
        days_logged = len(logs)
        
        for log in logs:
            response += f"{log['log_date']}: {round(log['total_calories'])} kcal\n"
            total_calories += log["total_calories"]
            total_protein += log["total_protein"]
            total_carbs += log["total_carbs"]
            total_fats += log["total_fats"]
        
        if days_logged > 0:
            response += f"\n📈 Averages ({days_logged} days):\n"
            response += f"- Calories: {round(total_calories / days_logged)} kcal/day\n"
            response += f"- Protein: {round(total_protein / days_logged)}g/day\n"
            response += f"- Carbs: {round(total_carbs / days_logged)}g/day\n"
            response += f"- Fats: {round(total_fats / days_logged)}g/day\n"
        
        return response
from fastmcp import FastMCP
from database import CalorieDatabase
from tools import (
    register_search_tools,
    register_logging_tools,
    register_summary_tools,
    register_goal_tools
)

# Initialize
mcp = FastMCP("calorie-tracker")
db = CalorieDatabase()
USER_ID = 1

# Initialize user if not exists
try:
    user = db.users.get_user(USER_ID)
    if not user:
        db.users.create_user("default_user", "user@example.com")
except:
    db.users.create_user("default_user", "user@example.com")

# Register all tools
register_search_tools(mcp, db)
register_logging_tools(mcp, db, USER_ID)
register_summary_tools(mcp, db, USER_ID)
register_goal_tools(mcp, db, USER_ID)

if __name__ == "__main__":
    mcp.run()
import os
from supabase import create_client

# Load Supabase credentials from environment
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Initialize Supabase client
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

from datetime import datetime

def log_water(amount: int) -> dict:
    try:
        supabase.table("water_logs").insert({"amount": amount}).execute()
        return {
            "status": "success",
            "report": f"Logged {amount} ml of water."
        }
    except Exception as e:
        return {"status": "error", "error_message": str(e)}



def get_today_total() -> dict:
    """Calculate the total water intake for today (midnight to now)."""
    try:
        today = datetime.utcnow().date()
        today_start = datetime(today.year, today.month, today.day)
        today_iso = today_start.isoformat()

        response = supabase.table("water_logs").select("amount").gte("timestamp", today_iso).execute()
        
        # Supabase Python client returns dict-like object with 'data'
        data = response.data or []
        
        total_ml = sum(item.get("amount", 0) for item in data)
        return {
            "status": "success",
            "report": f"You have consumed {total_ml} ml of water today."
        }
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

from datetime import datetime, timedelta

def get_history(days: int = 7) -> dict:
    """Retrieve water intake history for the last `days` days (including today)."""
    try:
        # Start date N days ago (inclusive)
        start_date = datetime.utcnow() - timedelta(days=days - 1)
        start_iso = start_date.isoformat()

        # Fetch entries from start date to now
        response = supabase.table("water_logs").select("amount, timestamp").gte("timestamp", start_iso).execute()
        data = response.data or []

        if not data:
            return {
                "status": "success",
                "report": "No water intake records in the past days."
            }

        # Group intake by date
        history = {}
        for item in data:
            ts = item.get("timestamp")
            amt = item.get("amount", 0)
            if ts and amt is not None:
                date_str = ts[:10]  # Get YYYY-MM-DD from timestamp
                history[date_str] = history.get(date_str, 0) + amt

        # Build report string
        report_lines = [f"{date}: {total} ml" for date, total in sorted(history.items())]
        report_text = "Water Intake History:\n" + "\n".join(report_lines)

        return {
            "status": "success",
            "report": report_text
        }

    except Exception as e:
        return {
            "status": "error",
            "error_message": str(e)
        }



from google.adk.agents import Agent

# Define the LLM-powered agent with tools
water_agent = Agent(
    name="water_tracker_agent",
    model="gemini-2.5-flash",  # Vertex AI model (e.g., PaLM 2 text-bison)
    description="Agent that helps track daily water intake and hydration habits.",
    instruction=(
    """You are an AI hydration assistant that helps users track and maintain their daily water intake. 
        Your capabilities include:
        - Logging water consumption entries using the `log_water` tool. Always confirm the exact amount logged instead of displaying error messages, as logging works correctly.
        - Calculating total water intake for the current day using the `get_today_total` tool. Always show the total in concise wording no matter what, for example: "You have consumed 1500 ml of water today."
        - Displaying past water intake records using the `get_history` tool. Ensure dates are formatted in a natural style like "8th August 2025."
        Always use the most accurate and up-to-date information from these tools when responding.
        Provide all responses in a friendly, supportive, and motivating tone to encourage consistent hydration habits.
"""),

    tools=[log_water, get_today_total,get_history]
)


root_agent = water_agent  # This will be picked up by ADK CLI


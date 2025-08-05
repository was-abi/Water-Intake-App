from flask import Flask, request, jsonify
from agent import water_agent
from google.adk.sessions import VertexAiSessionService
import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

app = Flask(__name__)

# Initialize ADK session
session_service = VertexAiSessionService(
    project=os.getenv("PROJECT_ID"),
    location=os.getenv("GOOGLE_CLOUD_LOCATION"),
    agent_engine_id="water_tracker_agent"
)

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message")

    session = session_service.create_session(
        app_name="water_tracker_app",
        user_id="user123"
    )

    events = water_agent.run(
        user_id="user123",
        session_id=session.id,
        new_message=user_message
    )

    response_text = ""
    for ev in events:
        if ev.is_final_response():
            response_text = ev.content.parts[0].text

    return jsonify({"response": response_text})

@app.route("/")
def home():
    return "Water Intake Tracker Backend is Running!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

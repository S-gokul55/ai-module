"""
AI Assistant Web Application
A Flask-based AI assistant with chat and task management features.
"""

from flask import Flask, render_template, request, jsonify
from datetime import datetime
import random
import re

app = Flask(__name__)

# ─────────────────────────────────────────────
#  In-memory task store (resets on restart)
# ─────────────────────────────────────────────
tasks = []
task_counter = 1          # simple auto-increment id


# ─────────────────────────────────────────────
#  AI Response Engine
# ─────────────────────────────────────────────
class AIEngine:
    """Simple rule-based AI response engine with keyword matching."""

    RESPONSES = {
        # Greetings
        r"\b(hi|hello|hey|howdy|greetings)\b": [
            "Hello! I'm ARIA, your AI assistant. How can I help you today?",
            "Hey there! Ready to assist — what's on your mind?",
            "Hi! Great to see you. What can I do for you?",
        ],
        # Farewells
        r"\b(bye|goodbye|see you|cya|later)\b": [
            "Goodbye! Have a wonderful day. Come back anytime!",
            "See you later! Don't hesitate to return if you need help.",
            "Take care! I'll be here whenever you need me.",
        ],
        # Thanks
        r"\b(thanks|thank you|thx|ty)\b": [
            "You're very welcome! Is there anything else I can help with?",
            "Happy to help! Let me know if you need anything else.",
            "Anytime! That's what I'm here for.",
        ],
        # Time / Date
        r"\b(time|date|today|what day)\b": [
            f"The current date and time is: {datetime.now().strftime('%A, %B %d, %Y — %I:%M %p')}.",
        ],
        # Help
        r"\b(help|assist|support|what can you do)\b": [
            (
                "I can help you with:\n\n"
                "• **Chat** — answer questions and have conversations\n"
                "• **Tasks** — manage your to-do list on the Dashboard\n"
                "• **Info** — provide information on a wide range of topics\n\n"
                "Just ask away!"
            ),
        ],
        # Weather (mock)
        r"\b(weather|temperature|forecast)\b": [
            "I don't have live weather data right now, but you can check weather.com or your phone's weather app for the latest forecast!",
        ],
        # Coding
        r"\b(code|programming|python|javascript|html|css|developer)\b": [
            "I love talking code! Whether it's Python, JavaScript, or web development, I'm happy to discuss concepts, debug ideas, or brainstorm solutions.",
            "Great topic! Software development is fascinating. What language or framework are you working with?",
        ],
        # AI / Tech
        r"\b(ai|artificial intelligence|machine learning|chatgpt|llm)\b": [
            "AI is evolving rapidly! From large language models to computer vision, there are exciting breakthroughs happening every day. What aspect interests you most?",
            "As an AI myself, I find the field fascinating! Is there a specific area of AI you'd like to explore?",
        ],
        # Tasks
        r"\b(task|todo|reminder|note)\b": [
            "You can manage your tasks on the **Dashboard** page! Add, view, and delete tasks to stay organised.",
        ],
        # Jokes
        r"\b(joke|funny|laugh|humor)\b": [
            "Why do programmers prefer dark mode? Because light attracts bugs! 🐛",
            "I told my computer I needed a break… now it won't stop sending me vacation ads.",
            "Why was the JavaScript developer sad? Because he didn't know how to 'null' his feelings.",
        ],
        # Name / Identity
        r"\b(your name|who are you|what are you|about you)\b": [
            "I'm **ARIA** — Adaptive Reasoning & Intelligence Assistant. Built to chat, assist, and make your day a little easier!",
        ],
    }

    FALLBACKS = [
        "That's an interesting question! I'm still learning, but I'd love to explore that topic further.",
        "Hmm, I'm not 100% sure about that one. Could you rephrase or give me more context?",
        "Great point! I'm processing that thought… Why don't you tell me more?",
        "I may not have a perfect answer for that, but I'm here to help however I can.",
        "Fascinating! Could you expand on what you mean? I want to make sure I give you the best response.",
    ]

    def respond(self, message: str) -> str:
        """Return a response string for the given user message."""
        msg_lower = message.lower().strip()

        for pattern, replies in self.RESPONSES.items():
            if re.search(pattern, msg_lower, re.IGNORECASE):
                return random.choice(replies)

        return random.choice(self.FALLBACKS)


ai = AIEngine()


# ─────────────────────────────────────────────
#  Page Routes
# ─────────────────────────────────────────────

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat")
def chat():
    return render_template("chat.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/about")
def about():
    return render_template("about.html")


# ─────────────────────────────────────────────
#  API — Chat
# ─────────────────────────────────────────────

@app.route("/api/chat", methods=["POST"])
def api_chat():
    """Receive a user message and return an AI response."""
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "No message provided."}), 400

    reply = ai.respond(user_message)
    return jsonify({
        "reply": reply,
        "timestamp": datetime.now().strftime("%I:%M %p"),
    })


# ─────────────────────────────────────────────
#  API — Tasks
# ─────────────────────────────────────────────

@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    """Return all tasks."""
    return jsonify({"tasks": tasks})


@app.route("/api/tasks", methods=["POST"])
def add_task():
    """Add a new task."""
    global task_counter
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    priority = data.get("priority", "medium")

    if not title:
        return jsonify({"error": "Task title is required."}), 400

    task = {
        "id": task_counter,
        "title": title,
        "priority": priority,
        "done": False,
        "created_at": datetime.now().strftime("%b %d, %Y %I:%M %p"),
    }
    tasks.append(task)
    task_counter += 1
    return jsonify({"task": task}), 201


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Delete a task by id."""
    global tasks
    original_len = len(tasks)
    tasks = [t for t in tasks if t["id"] != task_id]

    if len(tasks) == original_len:
        return jsonify({"error": "Task not found."}), 404

    return jsonify({"message": "Task deleted."})


@app.route("/api/tasks/<int:task_id>/toggle", methods=["PATCH"])
def toggle_task(task_id):
    """Toggle the done state of a task."""
    for task in tasks:
        if task["id"] == task_id:
            task["done"] = not task["done"]
            return jsonify({"task": task})
    return jsonify({"error": "Task not found."}), 404


# ─────────────────────────────────────────────
#  Entry Point
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("\n🤖  ARIA AI Assistant is running → http://127.0.0.1:5000\n")
    app.run(debug=True, host="127.0.0.1", port=5000)
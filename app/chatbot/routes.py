from datetime import datetime, timezone
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.chatbot.service import (
    get_user_chat_history,
    process_chat_query,
    clear_user_chat_history
)
from app.analytics.services import get_user_analytics_data

chatbot_bp = Blueprint('chatbot', __name__)


@chatbot_bp.route('/')
@login_required
def index():
    df, active_dataset = get_user_analytics_data(current_user)
    history = get_user_chat_history(current_user, limit=50)

    # Suggested prompt pills
    suggested_prompts = [
        "What is my total revenue?",
        "Which marketing channel performs best?",
        "What is my total marketing expenditure?",
        "Which campaign has the lowest ROAS?",
        "What is my conversion rate?",
        "Predict my future sales.",
        "How can I improve my marketing performance?",
        "Which campaign should receive more budget?",
        "Why are my sales declining?",
        "Give me a summary of my business performance."
    ]

    return render_template(
        'chatbot/index.html',
        has_dataset=bool(active_dataset and not df.empty),
        dataset=active_dataset,
        chat_history=history,
        suggested_prompts=suggested_prompts
    )


@chatbot_bp.route('/message', methods=['POST'])
@login_required
def send_message():
    data = request.get_json() or {}
    user_prompt = data.get('message', '').strip()

    if not user_prompt:
        return jsonify({'success': False, 'message': 'Message cannot be empty.'}), 400

    reply = process_chat_query(current_user, user_prompt)
    now_str = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')

    return jsonify({
        'success': True,
        'user_message': user_prompt,
        'assistant_reply': reply,
        'timestamp': now_str
    })


@chatbot_bp.route('/clear', methods=['POST'])
@login_required
def clear_history():
    clear_user_chat_history(current_user)
    return jsonify({'success': True, 'message': 'Chat history cleared successfully.'})

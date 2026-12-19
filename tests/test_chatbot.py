from app.models import ChatHistory
from app.chatbot.service import process_chat_query


def test_chatbot_empty_state_without_dataset(app, normal_user):
    with app.app_context():
        u = app.login_manager._user_callback(normal_user.id)
        reply = process_chat_query(u, "What is my total revenue?")
        assert "upload" in reply.lower() or "no business dataset" in reply.lower()


def test_chatbot_queries_with_dataset(app, normal_user, sample_dataset):
    with app.app_context():
        u = app.login_manager._user_callback(normal_user.id)

        # 1. Total revenue
        rev_reply = process_chat_query(u, "What is my total revenue?")
        assert "$" in rev_reply
        assert "Total Revenue" in rev_reply

        # 2. Marketing spend
        spend_reply = process_chat_query(u, "What is my total marketing expenditure?")
        assert "Expenditure" in spend_reply or "Total Marketing" in spend_reply

        # 3. Best channel
        best_reply = process_chat_query(u, "Which marketing channel performs best?")
        assert "Best Performing Channel" in best_reply

        # 4. Conversion rate
        cvr_reply = process_chat_query(u, "What is my conversion rate?")
        assert "Conversion Rate" in cvr_reply
        assert "%" in cvr_reply

        # 5. Predict sales
        pred_reply = process_chat_query(u, "Predict my future sales.")
        assert "Forecast" in pred_reply or "Machine Learning" in pred_reply


def test_chatbot_api_and_clear_history(auth_client, sample_dataset, app, normal_user):
    # Send message via API
    resp = auth_client.post('/chatbot/message', json={'message': 'Give me a summary of my business performance.'})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['success'] is True
    assert "Summary" in data['assistant_reply']

    with app.app_context():
        chats = ChatHistory.query.filter_by(user_id=normal_user.id).all()
        assert len(chats) >= 2  # user + assistant

    # Clear chat history
    clear_resp = auth_client.post('/chatbot/clear')
    assert clear_resp.status_code == 200
    assert clear_resp.get_json()['success'] is True

    with app.app_context():
        remaining = ChatHistory.query.filter_by(user_id=normal_user.id).all()
        assert len(remaining) == 0


def test_chatbot_user_isolation(client, normal_user, second_user, sample_dataset, app):
    # second_user has no dataset
    client.post('/auth/login', data={'login_id': second_user.username, 'password': 'Password123!'})

    resp = client.post('/chatbot/message', json={'message': 'What is my total revenue?'})
    data = resp.get_json()
    assert data['success'] is True
    # Should say no dataset, because sample_dataset belongs to normal_user, NOT second_user!
    assert "upload" in data['assistant_reply'].lower() or "no business dataset" in data['assistant_reply'].lower()

import pandas as pd
from app.analytics.services import get_user_analytics_data
from app.predictions.service import (
    train_revenue_forecast_model,
    simulate_budget_scenario
)


def test_revenue_forecast_model_training(app, normal_user, sample_dataset):
    with app.app_context():
        df, _ = get_user_analytics_data(normal_user)
        result = train_revenue_forecast_model(df)

        assert result['success'] is True
        assert 'metrics' in result
        assert 'r2_score' in result['metrics']
        assert 'mae' in result['metrics']
        assert 'rmse' in result['metrics']
        assert len(result['chart_data']['forecast_dates']) == 14
        assert len(result['chart_data']['forecast_revenue']) == 14
        assert len(result['explanation']) > 20


def test_forecast_insufficient_data():
    tiny_df = pd.DataFrame([
        {'date': '2024-01-01', 'revenue': 100, 'spend': 50, 'conversions': 2, 'customers': 2, 'clicks': 10, 'impressions': 100}
    ])
    result = train_revenue_forecast_model(tiny_df)
    assert result['success'] is False
    assert "Insufficient data" in result['message']


def test_budget_scenario_simulator(app, normal_user, sample_dataset):
    with app.app_context():
        df, _ = get_user_analytics_data(normal_user)
        sim = simulate_budget_scenario(df, new_spend_amount=250.0)

        assert sim is not None
        assert sim['target_spend'] == 250.0
        assert sim['predicted_revenue'] > 0
        assert sim['predicted_conversions'] > 0
        assert sim['predicted_roas'] > 0


def test_predictions_routes(auth_client, sample_dataset):
    # GET predictions view
    resp = auth_client.get('/predictions/')
    assert resp.status_code == 200
    assert b"Sales Predictions" in resp.data

    # POST simulate API
    api_resp = auth_client.post('/predictions/simulate', json={'spend': 300.0})
    assert api_resp.status_code == 200
    json_data = api_resp.get_json()
    assert json_data['success'] is True
    assert json_data['simulation']['target_spend'] == 300.0

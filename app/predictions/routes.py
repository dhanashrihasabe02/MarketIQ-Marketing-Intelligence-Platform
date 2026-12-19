import json
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.analytics.services import get_user_analytics_data
from app.predictions.service import (
    train_revenue_forecast_model,
    simulate_budget_scenario
)

predictions_bp = Blueprint('predictions', __name__)


@predictions_bp.route('/')
@login_required
def index():
    df, active_dataset = get_user_analytics_data(current_user)

    if not active_dataset or df.empty:
        return render_template('predictions/index.html', has_data=False, dataset=None)

    forecast_result = train_revenue_forecast_model(df)

    # Initial default simulation using current average daily spend
    initial_spend = forecast_result.get('avg_daily_spend', 100.0) if forecast_result['success'] else 100.0
    initial_simulation = simulate_budget_scenario(df, initial_spend) if forecast_result['success'] else None

    return render_template(
        'predictions/index.html',
        has_data=True,
        dataset=active_dataset,
        forecast=forecast_result,
        simulation=initial_simulation,
        chart_data_json=json.dumps(forecast_result.get('chart_data', {})) if forecast_result['success'] else '{}'
    )


@predictions_bp.route('/simulate', methods=['POST'])
@login_required
def simulate():
    df, active_dataset = get_user_analytics_data(current_user)
    if not active_dataset or df.empty:
        return jsonify({'success': False, 'message': 'No active dataset found.'}), 400

    data = request.get_json() or {}
    try:
        spend = float(data.get('spend', 0.0))
        if spend < 0:
            return jsonify({'success': False, 'message': 'Spend amount must be greater than or equal to 0.'}), 400
    except (ValueError, TypeError):
        return jsonify({'success': False, 'message': 'Invalid spend amount.'}), 400

    result = simulate_budget_scenario(df, spend)
    if not result:
        return jsonify({'success': False, 'message': 'Insufficient data for simulation.'}), 400

    return jsonify({'success': True, 'simulation': result})

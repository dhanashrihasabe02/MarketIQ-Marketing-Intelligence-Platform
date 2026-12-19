import json
from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from app.analytics.services import (
    get_user_analytics_data,
    calculate_kpi_summary,
    get_channel_performance,
    get_campaign_performance,
    get_time_series_data,
    get_key_insights
)

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    df, active_dataset = get_user_analytics_data(current_user)

    if not active_dataset or df.empty:
        return render_template(
            'dashboard/index.html',
            has_data=False,
            dataset=None
        )

    kpi = calculate_kpi_summary(df)
    channel_perf = get_channel_performance(df)
    campaign_perf = get_campaign_performance(df)
    time_series = get_time_series_data(df, group_by='date')
    insights = get_key_insights(df)

    # Prepare chart payloads for Chart.js
    channel_labels = [c['channel'] for c in channel_perf]
    channel_revenues = [c['revenue'] for c in channel_perf]
    channel_spends = [c['spend'] for c in channel_perf]
    channel_roas = [c['roas'] for c in channel_perf]

    top_campaigns = campaign_perf[:7]
    campaign_labels = [c['campaign'] for c in top_campaigns]
    campaign_revenues = [c['revenue'] for c in top_campaigns]
    campaign_spends = [c['spend'] for c in top_campaigns]

    chart_payload = {
        'time_series': time_series,
        'channels': {
            'labels': channel_labels,
            'revenues': channel_revenues,
            'spends': channel_spends,
            'roas': channel_roas
        },
        'campaigns': {
            'labels': campaign_labels,
            'revenues': campaign_revenues,
            'spends': campaign_spends
        }
    }

    return render_template(
        'dashboard/index.html',
        has_data=True,
        dataset=active_dataset,
        kpi=kpi,
        channels=channel_perf,
        campaigns=campaign_perf[:10],
        insights=insights,
        chart_data_json=json.dumps(chart_payload)
    )


@dashboard_bp.route('/api/chart-data')
@login_required
def api_chart_data():
    df, active_dataset = get_user_analytics_data(current_user)
    if not active_dataset or df.empty:
        return jsonify({'has_data': False})

    time_series = get_time_series_data(df, group_by='date')
    channel_perf = get_channel_performance(df)

    return jsonify({
        'has_data': True,
        'time_series': time_series,
        'channels': {
            'labels': [c['channel'] for c in channel_perf],
            'revenues': [c['revenue'] for c in channel_perf],
            'spends': [c['spend'] for c in channel_perf]
        }
    })

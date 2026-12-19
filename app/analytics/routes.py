import json
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.analytics.services import (
    get_user_analytics_data,
    calculate_kpi_summary,
    get_channel_performance,
    get_campaign_performance,
    get_time_series_data,
    get_key_insights
)

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/')
@login_required
def index():
    df, active_dataset = get_user_analytics_data(current_user)

    if not active_dataset or df.empty:
        return render_template('analytics/index.html', has_data=False, dataset=None)

    kpi = calculate_kpi_summary(df)
    channels = get_channel_performance(df)
    campaigns = get_campaign_performance(df)
    insights = get_key_insights(df)
    monthly_data = get_time_series_data(df, group_by='month')

    charts = {
        'channels': {
            'labels': [c['channel'] for c in channels],
            'revenues': [c['revenue'] for c in channels],
            'spends': [c['spend'] for c in channels],
            'roas': [c['roas'] for c in channels],
            'conversions': [c['conversions'] for c in channels],
            'cac': [c['cac'] for c in channels]
        },
        'monthly': monthly_data
    }

    return render_template(
        'analytics/index.html',
        has_data=True,
        dataset=active_dataset,
        kpi=kpi,
        channels=channels,
        campaigns=campaigns,
        insights=insights,
        charts_json=json.dumps(charts)
    )

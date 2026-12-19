from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.analytics.services import get_user_analytics_data, calculate_kpi_summary
from app.recommendations.service import generate_business_recommendations

recommendations_bp = Blueprint('recommendations', __name__)


@recommendations_bp.route('/')
@login_required
def index():
    df, active_dataset = get_user_analytics_data(current_user)

    if not active_dataset or df.empty:
        return render_template('recommendations/index.html', has_data=False, dataset=None)

    kpi = calculate_kpi_summary(df)
    recommendations = generate_business_recommendations(df)

    # Count by category/severity for summary badges
    critical_count = sum(1 for r in recommendations if r.get('severity') == 'critical')
    warning_count = sum(1 for r in recommendations if r.get('severity') == 'warning')
    opportunity_count = sum(1 for r in recommendations if r.get('severity') == 'opportunity')

    return render_template(
        'recommendations/index.html',
        has_data=True,
        dataset=active_dataset,
        kpi=kpi,
        recommendations=recommendations,
        critical_count=critical_count,
        warning_count=warning_count,
        opportunity_count=opportunity_count
    )

import pandas as pd
from app.analytics.services import (
    calculate_kpi_summary,
    get_channel_performance,
    get_key_insights,
    get_user_analytics_data
)


def test_calculate_kpi_summary():
    data = [
        {'revenue': 2000.0, 'spend': 500.0, 'conversions': 40, 'customers': 30, 'impressions': 10000, 'clicks': 800},
        {'revenue': 3000.0, 'spend': 500.0, 'conversions': 60, 'customers': 50, 'impressions': 15000, 'clicks': 1200}
    ]
    df = pd.DataFrame(data)
    kpi = calculate_kpi_summary(df)

    assert kpi['total_revenue'] == 5000.0
    assert kpi['total_spend'] == 1000.0
    assert kpi['net_profit'] == 4000.0
    assert kpi['roas'] == 5.0  # 5000 / 1000
    assert kpi['total_orders'] == 100
    assert kpi['total_customers'] == 80
    assert kpi['conversion_rate'] == 5.0  # 100 / 2000 * 100
    assert kpi['cac'] == 12.5  # 1000 / 80
    assert kpi['ctr'] == 8.0  # 2000 / 25000 * 100
    assert kpi['aov'] == 50.0  # 5000 / 100


def test_kpi_empty_and_zero_division():
    df_empty = pd.DataFrame()
    kpi_empty = calculate_kpi_summary(df_empty)
    assert kpi_empty['has_data'] is False
    assert kpi_empty['roas'] == 0.0
    assert kpi_empty['conversion_rate'] == 0.0

    # DataFrame with 0 spend and 0 clicks
    df_zeros = pd.DataFrame([{
        'revenue': 100.0, 'spend': 0.0, 'conversions': 5, 'customers': 5, 'impressions': 0, 'clicks': 0
    }])
    kpi_zeros = calculate_kpi_summary(df_zeros)
    assert kpi_zeros['roas'] == 0.0
    assert kpi_zeros['conversion_rate'] == 0.0
    assert kpi_zeros['cac'] == 0.0
    assert kpi_zeros['ctr'] == 0.0


def test_channel_performance_and_insights(app, normal_user, sample_dataset):
    with app.app_context():
        df, dataset = get_user_analytics_data(normal_user)
        channels = get_channel_performance(df)
        assert len(channels) == 2

        insights = get_key_insights(df)
        assert insights['best_channel_roas'] is not None
        assert insights['best_channel_roas']['channel'] in ['Google Ads', 'Facebook Ads']

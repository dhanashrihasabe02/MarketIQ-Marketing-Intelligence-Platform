import pandas as pd
import numpy as np
from sqlalchemy import func
from app.extensions import db
from app.models import BusinessRecord, Dataset


def get_user_analytics_data(user, dataset_id=None):
    """
    Fetches records for the active dataset (or specified dataset) belonging to the user.
    Returns (records_df, active_dataset).
    """
    if dataset_id:
        dataset = Dataset.query.filter_by(id=dataset_id, user_id=user.id).first()
    else:
        dataset = user.get_active_dataset()

    if not dataset:
        return pd.DataFrame(), None

    query = BusinessRecord.query.filter_by(dataset_id=dataset.id, user_id=user.id).order_by(BusinessRecord.date.asc())
    records = query.all()

    if not records:
        return pd.DataFrame(), dataset

    data = [r.to_dict() for r in records]
    df = pd.DataFrame(data)
    df['date'] = pd.to_datetime(df['date'])
    return df, dataset


def calculate_kpi_summary(df):
    """
    Calculates primary business metrics handling edge cases (division by zero, empty data).
    """
    if df.empty:
        return {
            'has_data': False,
            'total_revenue': 0.0,
            'total_spend': 0.0,
            'total_orders': 0,
            'total_customers': 0,
            'total_impressions': 0,
            'total_clicks': 0,
            'net_profit': 0.0,
            'roas': 0.0,
            'conversion_rate': 0.0,
            'cac': 0.0,
            'ctr': 0.0,
            'aov': 0.0
        }

    total_revenue = float(df['revenue'].sum())
    total_spend = float(df['spend'].sum())
    total_orders = int(df['conversions'].sum())
    total_customers = int(df['customers'].sum())
    total_impressions = int(df['impressions'].sum())
    total_clicks = int(df['clicks'].sum())
    net_profit = total_revenue - total_spend

    # Safe divisions
    roas = (total_revenue / total_spend) if total_spend > 0 else 0.0
    conversion_rate = (total_orders / total_clicks * 100.0) if total_clicks > 0 else 0.0
    cac = (total_spend / total_customers) if total_customers > 0 else 0.0
    ctr = (total_clicks / total_impressions * 100.0) if total_impressions > 0 else 0.0
    aov = (total_revenue / total_orders) if total_orders > 0 else 0.0

    return {
        'has_data': True,
        'total_revenue': round(total_revenue, 2),
        'total_spend': round(total_spend, 2),
        'total_orders': total_orders,
        'total_customers': total_customers,
        'total_impressions': total_impressions,
        'total_clicks': total_clicks,
        'net_profit': round(net_profit, 2),
        'roas': round(roas, 2),
        'conversion_rate': round(conversion_rate, 2),
        'cac': round(cac, 2),
        'ctr': round(ctr, 2),
        'aov': round(aov, 2)
    }


def get_channel_performance(df):
    """Aggregates metrics by channel with computed ROAS, CAC, CTR, and Conv Rate."""
    if df.empty:
        return []

    grouped = df.groupby('channel').agg({
        'revenue': 'sum',
        'spend': 'sum',
        'clicks': 'sum',
        'impressions': 'sum',
        'conversions': 'sum',
        'customers': 'sum'
    }).reset_index()

    channels = []
    for _, row in grouped.iterrows():
        spend = float(row['spend'])
        rev = float(row['revenue'])
        clicks = int(row['clicks'])
        impr = int(row['impressions'])
        conv = int(row['conversions'])
        cust = int(row['customers'])

        roas = (rev / spend) if spend > 0 else (rev if rev > 0 else 0.0)
        cvr = (conv / clicks * 100.0) if clicks > 0 else 0.0
        cac = (spend / cust) if cust > 0 else 0.0
        ctr = (clicks / impr * 100.0) if impr > 0 else 0.0

        channels.append({
            'channel': row['channel'],
            'revenue': round(rev, 2),
            'spend': round(spend, 2),
            'profit': round(rev - spend, 2),
            'roas': round(roas, 2),
            'conversion_rate': round(cvr, 2),
            'cac': round(cac, 2),
            'ctr': round(ctr, 2),
            'conversions': conv,
            'clicks': clicks,
            'impressions': impr,
            'customers': cust
        })

    # Sort by revenue descending
    channels.sort(key=lambda x: x['revenue'], reverse=True)
    return channels


def get_campaign_performance(df):
    """Aggregates metrics by campaign."""
    if df.empty:
        return []

    grouped = df.groupby(['campaign', 'channel']).agg({
        'revenue': 'sum',
        'spend': 'sum',
        'clicks': 'sum',
        'impressions': 'sum',
        'conversions': 'sum',
        'customers': 'sum'
    }).reset_index()

    campaigns = []
    for _, row in grouped.iterrows():
        spend = float(row['spend'])
        rev = float(row['revenue'])
        clicks = int(row['clicks'])
        impr = int(row['impressions'])
        conv = int(row['conversions'])
        cust = int(row['customers'])

        roas = (rev / spend) if spend > 0 else (rev if rev > 0 else 0.0)
        cvr = (conv / clicks * 100.0) if clicks > 0 else 0.0
        cac = (spend / cust) if cust > 0 else 0.0
        ctr = (clicks / impr * 100.0) if impr > 0 else 0.0

        campaigns.append({
            'campaign': row['campaign'],
            'channel': row['channel'],
            'revenue': round(rev, 2),
            'spend': round(spend, 2),
            'profit': round(rev - spend, 2),
            'roas': round(roas, 2),
            'conversion_rate': round(cvr, 2),
            'cac': round(cac, 2),
            'ctr': round(ctr, 2),
            'conversions': conv,
            'clicks': clicks,
            'impressions': impr,
            'customers': cust
        })

    campaigns.sort(key=lambda x: x['revenue'], reverse=True)
    return campaigns


def get_time_series_data(df, group_by='date'):
    """
    Returns time series trends for charts.
    group_by: 'date' for daily, or 'month' for monthly
    """
    if df.empty:
        return {'labels': [], 'revenue': [], 'spend': [], 'profit': [], 'conversions': []}

    df_copy = df.copy()
    if group_by == 'month':
        df_copy['period'] = df_copy['date'].dt.to_period('M').astype(str)
    else:
        df_copy['period'] = df_copy['date'].dt.strftime('%Y-%m-%d')

    grouped = df_copy.groupby('period').agg({
        'revenue': 'sum',
        'spend': 'sum',
        'conversions': 'sum'
    }).reset_index().sort_values('period')

    grouped['profit'] = grouped['revenue'] - grouped['spend']

    return {
        'labels': grouped['period'].tolist(),
        'revenue': [round(float(v), 2) for v in grouped['revenue']],
        'spend': [round(float(v), 2) for v in grouped['spend']],
        'profit': [round(float(v), 2) for v in grouped['profit']],
        'conversions': [int(v) for v in grouped['conversions']]
    }


def get_key_insights(df):
    """
    Computes best/worst channel, best campaign, and period-over-period revenue growth.
    """
    if df.empty:
        return {
            'best_channel_roas': None,
            'best_channel_revenue': None,
            'lowest_channel_roas': None,
            'best_campaign': None,
            'revenue_growth_pct': 0.0
        }

    channels = get_channel_performance(df)
    campaigns = get_campaign_performance(df)

    # Filter out channels with zero spend for lowest ROAS calculation
    paid_channels = [c for c in channels if c['spend'] > 0]
    
    best_roas_channel = max(paid_channels, key=lambda x: x['roas']) if paid_channels else (channels[0] if channels else None)
    lowest_roas_channel = min(paid_channels, key=lambda x: x['roas']) if paid_channels else None
    best_revenue_channel = channels[0] if channels else None
    best_campaign = campaigns[0] if campaigns else None

    # Revenue growth: split into first half and second half of time range
    sorted_df = df.sort_values('date')
    mid_point = len(sorted_df) // 2
    if mid_point > 0:
        first_half_rev = sorted_df.iloc[:mid_point]['revenue'].sum()
        second_half_rev = sorted_df.iloc[mid_point:]['revenue'].sum()
        if first_half_rev > 0:
            growth_pct = ((second_half_rev - first_half_rev) / first_half_rev) * 100.0
        else:
            growth_pct = 100.0 if second_half_rev > 0 else 0.0
    else:
        growth_pct = 0.0

    return {
        'best_channel_roas': best_roas_channel,
        'best_channel_revenue': best_revenue_channel,
        'lowest_channel_roas': lowest_roas_channel,
        'best_campaign': best_campaign,
        'revenue_growth_pct': round(growth_pct, 1)
    }

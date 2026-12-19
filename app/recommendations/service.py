from app.analytics.services import (
    calculate_kpi_summary,
    get_channel_performance,
    get_campaign_performance,
    get_key_insights
)


def generate_business_recommendations(df):
    """
    Analyzes user business records and produces actionable AI-driven recommendations.
    Each recommendation contains:
    - category ('Budget Allocation', 'Creative Optimization', 'Funnel Friction', 'Scale Opportunity')
    - severity ('critical', 'warning', 'opportunity', 'info')
    - identified_issue
    - supporting_metric
    - suggested_action
    - expected_benefit
    - is_estimate (always True to indicate non-guaranteed projection)
    """
    if df.empty:
        return []

    kpi = calculate_kpi_summary(df)
    channels = get_channel_performance(df)
    campaigns = get_campaign_performance(df)
    insights = get_key_insights(df)

    recommendations = []

    # 1. Budget reallocation: Low ROAS vs High ROAS channel
    paid_channels = [c for c in channels if c['spend'] > 50]
    if len(paid_channels) >= 2:
        top_channel = max(paid_channels, key=lambda x: x['roas'])
        worst_channel = min(paid_channels, key=lambda x: x['roas'])

        if top_channel['channel'] != worst_channel['channel'] and worst_channel['roas'] < 2.0:
            shift_amount = round(worst_channel['spend'] * 0.35, 2)
            est_extra_rev = round(shift_amount * (top_channel['roas'] - worst_channel['roas']), 2)

            recommendations.append({
                'category': 'Budget Allocation',
                'severity': 'critical' if worst_channel['roas'] < 1.0 else 'warning',
                'title': f"Shift underperforming budget from {worst_channel['channel']} to {top_channel['channel']}",
                'identified_issue': (
                    f"Marketing channel '{worst_channel['channel']}' is generating an inefficient ROAS of {worst_channel['roas']}x "
                    f"on ${worst_channel['spend']:,.2f} total spend."
                ),
                'supporting_metric': (
                    f"{worst_channel['channel']} ROAS: {worst_channel['roas']}x vs {top_channel['channel']} ROAS: {top_channel['roas']}x "
                    f"(Difference: {top_channel['roas'] - worst_channel['roas']:.2f}x return per dollar)."
                ),
                'suggested_action': (
                    f"Reallocate approximately 35% (${shift_amount:,.2f}) of the budget currently allocated to "
                    f"{worst_channel['channel']} directly into {top_channel['channel']} scaling."
                ),
                'expected_benefit': (
                    f"Estimated potential revenue boost of +${est_extra_rev:,.2f} without increasing overall marketing expenditure. "
                    f"(Note: Estimated projection based on historical channel efficiency)."
                ),
                'is_estimate': True
            })

    # 2. Campaign ROAS < 1.0 (Losing money on ad spend)
    unprofitable_campaigns = [c for c in campaigns if c['spend'] > 100 and c['roas'] < 1.0]
    for camp in unprofitable_campaigns[:2]:
        loss = camp['spend'] - camp['revenue']
        recommendations.append({
            'category': 'Unprofitable Ad Spend',
            'severity': 'critical',
            'title': f"Pause or overhaul campaign '{camp['campaign']}'",
            'identified_issue': (
                f"Campaign '{camp['campaign']}' on {camp['channel']} is operating at a net loss (ROAS {camp['roas']}x), "
                f"burning ${camp['spend']:,.2f} to generate only ${camp['revenue']:,.2f}."
            ),
            'supporting_metric': f"ROAS: {camp['roas']}x | Net Loss: -${loss:,.2f} | CAC: ${camp['cac']:.2f}",
            'suggested_action': (
                f"Immediately pause active bids on '{camp['campaign']}'. Audit negative keywords, audience exclusion lists, "
                f"and messaging before re-enabling."
            ),
            'expected_benefit': (
                f"Saves up to ${camp['spend']:,.2f} in wasted ad spend and immediately raises platform-wide blended ROAS. "
                f"(Estimated financial saving)."
            ),
            'is_estimate': True
        })

    # 3. Funnel Friction: High Clicks / High CTR but low Conversion Rate (< 1.5%)
    funnel_issues = [c for c in campaigns if c['clicks'] >= 100 and c['conversion_rate'] < 2.0]
    if funnel_issues:
        funnel_campaign = min(funnel_issues, key=lambda x: x['conversion_rate'])
        recommendations.append({
            'category': 'Funnel Friction',
            'severity': 'warning',
            'title': f"Optimize landing page conversion funnel for '{funnel_campaign['campaign']}'",
            'identified_issue': (
                f"Ad creatives are driving traffic successfully ({funnel_campaign['clicks']:,} clicks, CTR {funnel_campaign['ctr']}%), "
                f"but visitors are dropping off before converting (conversion rate is only {funnel_campaign['conversion_rate']}%)."
            ),
            'supporting_metric': (
                f"Clicks: {funnel_campaign['clicks']:,} | Conversion Rate: {funnel_campaign['conversion_rate']}% "
                f"(Industry average benchmark: 2.5% - 4.0%)."
            ),
            'suggested_action': (
                "Conduct A/B testing on the destination landing page: streamline checkout flow, add social proof testimonials, "
                "reduce form fields, and improve page load speed on mobile devices."
            ),
            'expected_benefit': (
                f"Increasing conversion rate from {funnel_campaign['conversion_rate']}% to 3.0% would yield approximately "
                f"{int(funnel_campaign['clicks'] * 0.03 - funnel_campaign['conversions'])} additional orders with no extra ad spend. "
                f"(Projected model outcome)."
            ),
            'is_estimate': True
        })

    # 4. Ad Creative Fatigue: High Impressions but Low CTR (< 1.0%)
    creative_fatigue = [c for c in campaigns if c['impressions'] >= 5000 and c['ctr'] < 1.0]
    if creative_fatigue:
        worst_ctr_camp = min(creative_fatigue, key=lambda x: x['ctr'])
        recommendations.append({
            'category': 'Creative Optimization',
            'severity': 'opportunity',
            'title': f"Refresh ad creatives & hooks for '{worst_ctr_camp['campaign']}'",
            'identified_issue': (
                f"Campaign '{worst_ctr_camp['campaign']}' has high reach ({worst_ctr_camp['impressions']:,} impressions), "
                f"but is generating below-average click engagement with a CTR of only {worst_ctr_camp['ctr']}%."
            ),
            'supporting_metric': f"CTR: {worst_ctr_camp['ctr']}% on {worst_ctr_camp['impressions']:,} impressions.",
            'suggested_action': (
                "Rotate new video hooks, test bold visual contrasts, and update headlines to combat audience creative fatigue "
                "and improve relevance scores."
            ),
            'expected_benefit': (
                f"Boosting CTR from {worst_ctr_camp['ctr']}% to 2.0% would drive {int(worst_ctr_camp['impressions'] * 0.02 - worst_ctr_camp['clicks'])} "
                f"more qualified visitors to your sales funnel. (Estimated benchmark)."
            ),
            'is_estimate': True
        })

    # 5. Scaling High-Performing Channel
    if paid_channels:
        best_channel = max(paid_channels, key=lambda x: x['roas'])
        if best_channel['roas'] >= 3.0:
            recommendations.append({
                'category': 'Scale Opportunity',
                'severity': 'opportunity',
                'title': f"Scale budget on champion channel '{best_channel['channel']}'",
                'identified_issue': (
                    f"'{best_channel['channel']}' is currently your top-performing channel with an outstanding ROAS of {best_channel['roas']}x "
                    f"and low CAC (${best_channel['cac']:.2f})."
                ),
                'supporting_metric': (
                    f"ROAS: {best_channel['roas']}x | Revenue: ${best_channel['revenue']:,.2f} | CAC: ${best_channel['cac']:.2f}."
                ),
                'suggested_action': (
                    f"Gradually scale budget for '{best_channel['channel']}' by 15-20% week-over-week while monitoring "
                    f"marginal CAC to avoid audience saturation."
                ),
                'expected_benefit': (
                    f"A 20% budget expansion (${best_channel['spend'] * 0.2:,.2f}) at current efficiency could generate "
                    f"approximately +${(best_channel['spend'] * 0.2) * best_channel['roas']:,.2f} in additional top-line revenue. "
                    f"(Estimated scaling scenario)."
                ),
                'is_estimate': True
            })

    # 6. Trend check: Negative revenue growth
    if insights['revenue_growth_pct'] < -5.0:
        recommendations.append({
            'category': 'Revenue Trend',
            'severity': 'critical',
            'title': "Reverse declining revenue velocity across recent periods",
            'identified_issue': (
                f"Overall business revenue has dropped by {abs(insights['revenue_growth_pct'])}% in the latter half of the recorded timeframe."
            ),
            'supporting_metric': f"Period-over-period revenue growth: {insights['revenue_growth_pct']}%.",
            'suggested_action': (
                "Launch an email re-engagement campaign to past customers and introduce limited-time bundle promotions "
                "to stimulate immediate repeat purchase frequency."
            ),
            'expected_benefit': (
                "Stabilizes short-term cash flow and recaptures lapsed customer lifetime value. (Estimated projection)."
            ),
            'is_estimate': True
        })

    return recommendations

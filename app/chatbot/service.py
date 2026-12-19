import re
import os
import requests
from flask import current_app
from app.extensions import db
from app.models import ChatHistory
from app.analytics.services import (
    get_user_analytics_data,
    calculate_kpi_summary,
    get_channel_performance,
    get_campaign_performance,
    get_key_insights
)
from app.predictions.service import train_revenue_forecast_model
from app.recommendations.service import generate_business_recommendations


def get_user_chat_history(user, limit=50):
    """Retrieves recent chat history for the user."""
    records = ChatHistory.query.filter_by(user_id=user.id).order_by(ChatHistory.created_at.asc()).limit(limit).all()
    return [r.to_dict() for r in records]


def save_chat_message(user, sender, message):
    """Saves a chat message into the database."""
    entry = ChatHistory(
        user_id=user.id,
        sender=sender,
        message=message
    )
    db.session.add(entry)
    db.session.commit()
    return entry


def clear_user_chat_history(user):
    """Deletes all chat history for the user."""
    ChatHistory.query.filter_by(user_id=user.id).delete()
    db.session.commit()


def generate_offline_analytics_response(prompt_lower, df, kpi, channels, campaigns, insights, recommendations):
    """
    Precision natural language processing rule engine for all business intelligence questions.
    Provides accurate, data-backed answers directly from the user's active dataset.
    """
    # 1. Total revenue
    if any(q in prompt_lower for q in ['total revenue', 'how much revenue', 'what is my revenue', 'gross sales', 'sales total', 'what is my total revenue']):
        return (
            f"💰 **Total Revenue:** **${kpi['total_revenue']:,.2f}**\n\n"
            f"Across your active dataset, this was generated from **{kpi['total_orders']:,}** total conversions "
            f"at an Average Order Value (AOV) of **${kpi['aov']:.2f}**."
        )

    # 2. Total marketing expenditure / spend
    if any(q in prompt_lower for q in ['total marketing spend', 'total spend', 'marketing expenditure', 'ad spend', 'how much did i spend', 'total marketing expenditure', 'marketing spend']):
        return (
            f"📊 **Total Marketing Expenditure:** **${kpi['total_spend']:,.2f}**\n\n"
            f"This spend generated **{kpi['total_impressions']:,}** impressions and **{kpi['total_clicks']:,}** clicks, "
            f"resulting in an overall blended ROAS of **{kpi['roas']:.2f}x**."
        )

    # 3. Best performing marketing channel (check before generic summary)
    if any(q in prompt_lower for q in [
        'best marketing channel', 'best performing channel', 'which marketing channel',
        'which channel performs best', 'channel performs best', 'top channel', 'highest roas channel',
        'top marketing channel', 'best channel'
    ]) or ('channel' in prompt_lower and 'best' in prompt_lower):
        best_roas = insights['best_channel_roas']
        best_rev = insights['best_channel_revenue']
        if not best_roas:
            return "No paid channels with spend found in the dataset to evaluate performance."
        return (
            f"🏆 **Best Performing Channel (by ROAS):** **{best_roas['channel']}**\n\n"
            f"- **ROAS:** **{best_roas['roas']}x**\n"
            f"- **Revenue Generated:** ${best_roas['revenue']:,.2f}\n"
            f"- **Ad Spend:** ${best_roas['spend']:,.2f}\n"
            f"- **Customer Acquisition Cost (CAC):** ${best_roas['cac']:.2f}\n\n"
            f"*(Note: By sheer top-line revenue volume, **{best_rev['channel']}** also generated ${best_rev['revenue']:,.2f}).*"
        )

    # 4. Lowest performing channel or lowest ROAS campaign
    if any(q in prompt_lower for q in ['lowest roas', 'lowest performing', 'worst channel', 'worst campaign', 'least effective']):
        paid_camps = [c for c in campaigns if c['spend'] > 0]
        if not paid_camps:
            return "No campaigns with active spend were found in your dataset."
        lowest_camp = min(paid_camps, key=lambda x: x['roas'])
        lowest_chan = insights['lowest_channel_roas']

        response = (
            f"⚠️ **Lowest Performing Campaign by ROAS:** **{lowest_camp['campaign']}** ({lowest_camp['channel']})\n\n"
            f"- **ROAS:** **{lowest_camp['roas']}x**\n"
            f"- **Spend:** ${lowest_camp['spend']:,.2f}\n"
            f"- **Revenue:** ${lowest_camp['revenue']:,.2f}\n"
            f"- **Net Loss/Gain:** ${lowest_camp['profit']:,.2f}\n"
            f"- **CAC:** ${lowest_camp['cac']:.2f}\n\n"
        )
        if lowest_chan and lowest_chan['channel'] != lowest_camp['channel']:
            response += f"At the channel level, **{lowest_chan['channel']}** has the lowest overall ROAS at **{lowest_chan['roas']}x**."
        return response

    # 5. Conversion rate & CTR
    if any(q in prompt_lower for q in ['conversion rate', 'what is my conversion rate', 'cvr', 'click through rate', 'ctr']):
        return (
            f"🎯 **Conversion & Engagement Metrics:**\n\n"
            f"- **Blended Conversion Rate:** **{kpi['conversion_rate']}%** ({kpi['total_orders']:,} orders from {kpi['total_clicks']:,} clicks)\n"
            f"- **Click-Through Rate (CTR):** **{kpi['ctr']}%** ({kpi['total_clicks']:,} clicks from {kpi['total_impressions']:,} impressions)\n"
            f"- **Customer Acquisition Cost (CAC):** **${kpi['cac']:.2f}** per acquired customer."
        )

    # 6. Future sales predictions / forecast
    if any(q in prompt_lower for q in ['predict', 'forecast', 'future sales', 'future revenue', 'sales projection']):
        forecast = train_revenue_forecast_model(df)
        if not forecast['success']:
            return f"🔮 **Machine Learning Forecast Status:**\n\n{forecast['message']}"

        next_7_days_rev = sum(forecast['chart_data']['forecast_revenue'][:7])
        return (
            f"🔮 **Machine Learning Sales & Revenue Forecast:**\n\n"
            f"- **Projected Revenue (Next 7 Days):** **${next_7_days_rev:,.2f}**\n"
            f"- **Model R² Evaluation Score:** **{forecast['metrics']['r2_score']}**\n"
            f"- **Mean Absolute Error (MAE):** ${forecast['metrics']['mae']:.2f}\n\n"
            f"**Insight:** {forecast['explanation']}"
        )

    # 7. How to improve marketing performance
    if any(q in prompt_lower for q in ['how can i improve', 'improve my marketing', 'improve performance', 'optimize marketing', 'recommendations']):
        if not recommendations:
            return "Your current marketing performance is strong across all tracked channels. Continue monitoring daily CAC and conversion funnels."
        
        bullets = []
        for i, rec in enumerate(recommendations[:3], 1):
            bullets.append(
                f"**{i}. {rec['title']}**\n"
                f"- *Issue:* {rec['identified_issue']}\n"
                f"- *Action:* {rec['suggested_action']}\n"
                f"- *Expected Benefit:* {rec['expected_benefit']}"
            )
        return "💡 **Key Recommendations to Improve Performance:**\n\n" + "\n\n".join(bullets)

    # 8. Which campaign should receive more budget
    if any(q in prompt_lower for q in ['more budget', 'increase budget', 'scale campaign', 'which campaign should receive more', 'budget allocation']):
        paid_camps = [c for c in campaigns if c['spend'] > 0 and c['roas'] >= 2.5]
        if paid_camps:
            top_camp = max(paid_camps, key=lambda x: x['roas'])
            return (
                f"📈 **Budget Expansion Recommendation:**\n\n"
                f"You should allocate more budget to **'{top_camp['campaign']}'** on **{top_camp['channel']}**.\n\n"
                f"- **Current ROAS:** **{top_camp['roas']}x**\n"
                f"- **Current Spend:** ${top_camp['spend']:,.2f}\n"
                f"- **Revenue Produced:** ${top_camp['revenue']:,.2f}\n"
                f"- **CAC:** ${top_camp['cac']:.2f}\n\n"
                f"**Recommended Move:** Increase budget by 15-25% to capture additional market share while the marginal CAC remains low."
            )
        else:
            best_chan = insights['best_channel_roas']
            return (
                f"📈 **Budget Expansion Recommendation:**\n\n"
                f"Allocate additional budget to your top channel **{best_chan['channel']}** (ROAS: **{best_chan['roas']}x**)."
            )

    # 9. Why are sales declining or sales trends
    if any(q in prompt_lower for q in ['declining', 'sales trend', 'why are sales', 'growth', 'are sales increasing']):
        growth = insights['revenue_growth_pct']
        direction = "increased" if growth > 0 else "decreased"
        status_emoji = "📈" if growth > 0 else "📉"
        return (
            f"{status_emoji} **Sales Trend Analysis:**\n\n"
            f"Revenue has **{direction} by {abs(growth)}%** when comparing the first half of your historical data to the second half.\n\n"
            f"- **Net Profit:** ${kpi['net_profit']:,.2f}\n"
            f"- **Total Conversions:** {kpi['total_orders']:,}\n"
            f"- **Blended ROAS:** {kpi['roas']}x\n\n"
            f"To accelerate growth, check the **AI Recommendations** tab for immediate budget shifts and creative refreshes."
        )

    # 10. Summary of business performance
    if any(q in prompt_lower for q in ['summary', 'overview', 'business performance', 'give me a summary', 'hello', 'hi', 'help']):
        return (
            f"📋 **Executive Business Intelligence Summary:**\n\n"
            f"- **Total Revenue:** ${kpi['total_revenue']:,.2f}\n"
            f"- **Marketing Spend:** ${kpi['total_spend']:,.2f}\n"
            f"- **Net Return / Profit:** ${kpi['net_profit']:,.2f}\n"
            f"- **Blended ROAS:** **{kpi['roas']}x**\n"
            f"- **Conversion Rate:** **{kpi['conversion_rate']}%**\n"
            f"- **Customer Acquisition Cost (CAC):** **${kpi['cac']:.2f}**\n"
            f"- **Top Channel:** **{insights['best_channel_roas']['channel'] if insights['best_channel_roas'] else 'N/A'}** "
            f"({insights['best_channel_roas']['roas'] if insights['best_channel_roas'] else 0}x ROAS)\n\n"
            f"Ask me anything specific like *'What is my ROAS?'*, *'Predict future sales'*, or *'Which campaign should receive more budget?'*"
        )

    # Fallback default answer based on current dataset
    return (
        f"Based on your active dataset ({len(df):,} records):\n\n"
        f"- **Revenue:** ${kpi['total_revenue']:,.2f}\n"
        f"- **Spend:** ${kpi['total_spend']:,.2f}\n"
        f"- **ROAS:** {kpi['roas']}x\n"
        f"- **Conversion Rate:** {kpi['conversion_rate']}%\n\n"
        f"You can ask me questions such as:\n"
        f"1. *What is my total revenue?*\n"
        f"2. *Which marketing channel performs best?*\n"
        f"3. *What is my total marketing expenditure?*\n"
        f"4. *Which campaign has the lowest ROAS?*\n"
        f"5. *Predict my future sales.*"
    )


def call_llm_with_context(prompt, system_prompt, api_key, provider='gemini'):
    """
    Optional external LLM enhancement. Strictly grounds the model on computed facts.
    """
    try:
        if provider == 'gemini' and api_key:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
            payload = {
                "contents": [
                    {"role": "user", "parts": [{"text": f"{system_prompt}\n\nUser Question: {prompt}"}]}
                ]
            }
            resp = requests.post(url, json=payload, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                return data['candidates'][0]['content']['parts'][0]['text']
        elif provider == 'openai' and api_key:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {"Authorization": f"Bearer {api_key}"}
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.2
            }
            resp = requests.post(url, json=payload, headers=headers, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                return data['choices'][0]['message']['content']
    except Exception:
        pass
    return None


def process_chat_query(user, user_prompt):
    """
    Main entry point for chatbot interactions:
    1. Validates user prompt.
    2. Fetches user's active dataset.
    3. Handles empty state if no dataset is uploaded.
    4. Computes analytics metrics.
    5. Optionally queries LLM with verified ground truth context or returns analytics response.
    6. Persists conversation history.
    """
    prompt = user_prompt.strip()
    if not prompt:
        return "Please enter a question about your business data."

    # Save user message
    save_chat_message(user, 'user', prompt)

    # Check for active dataset
    df, active_dataset = get_user_analytics_data(user)
    if not active_dataset or df.empty:
        assistant_reply = (
            "👋 Welcome! I am your **Business Intelligence AI Assistant**.\n\n"
            "I don't see any business dataset in your account yet. "
            "Please go to **[Upload Data](/datasets)** and upload a CSV or Excel file (or load the sample dataset) "
            "so I can analyze your revenue, ROAS, campaigns, and provide accurate sales forecasts!"
        )
        save_chat_message(user, 'assistant', assistant_reply)
        return assistant_reply

    # Calculate real metrics
    kpi = calculate_kpi_summary(df)
    channels = get_channel_performance(df)
    campaigns = get_campaign_performance(df)
    insights = get_key_insights(df)
    recommendations = generate_business_recommendations(df)

    prompt_lower = prompt.lower()

    # Check if external LLM API key is available
    gemini_key = current_app.config.get('GEMINI_API_KEY')
    openai_key = current_app.config.get('OPENAI_API_KEY')

    assistant_reply = None
    if gemini_key or openai_key:
        ground_truth_context = (
            f"You are the Business Intelligence AI Assistant for MarketIQ. "
            f"Answer the user's question accurately using ONLY the following verified ground-truth business metrics from their database.\n"
            f"DO NOT invent or extrapolate facts not in this context:\n"
            f"- Total Revenue: ${kpi['total_revenue']:,.2f}\n"
            f"- Total Marketing Spend: ${kpi['total_spend']:,.2f}\n"
            f"- Net Profit: ${kpi['net_profit']:,.2f}\n"
            f"- Blended ROAS: {kpi['roas']}x\n"
            f"- Conversion Rate: {kpi['conversion_rate']}%\n"
            f"- Customer Acquisition Cost (CAC): ${kpi['cac']:.2f}\n"
            f"- Click-Through Rate (CTR): {kpi['ctr']}%\n"
            f"- Best Channel by ROAS: {insights['best_channel_roas']['channel'] if insights['best_channel_roas'] else 'N/A'} ({insights['best_channel_roas']['roas'] if insights['best_channel_roas'] else 0}x)\n"
            f"- Lowest Channel by ROAS: {insights['lowest_channel_roas']['channel'] if insights['lowest_channel_roas'] else 'N/A'} ({insights['lowest_channel_roas']['roas'] if insights['lowest_channel_roas'] else 0}x)\n"
            f"- Period Revenue Growth: {insights['revenue_growth_pct']}%\n"
            f"Format response with clean Markdown and emojis."
        )
        if gemini_key:
            assistant_reply = call_llm_with_context(prompt, ground_truth_context, gemini_key, provider='gemini')
        elif openai_key:
            assistant_reply = call_llm_with_context(prompt, ground_truth_context, openai_key, provider='openai')

    # If no LLM or LLM failed/offline, use the data-backed rule engine
    if not assistant_reply:
        assistant_reply = generate_offline_analytics_response(
            prompt_lower, df, kpi, channels, campaigns, insights, recommendations
        )

    # Save assistant message
    save_chat_message(user, 'assistant', assistant_reply)
    return assistant_reply

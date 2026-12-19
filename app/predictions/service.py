import numpy as np
import pandas as pd
from datetime import timedelta
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error, root_mean_squared_error


def train_revenue_forecast_model(df):
    """
    Trains a regression model to predict daily revenue based on time index,
    spend, day of week, and lag features.
    Returns (model_metrics, forecast_data, explanation).
    """
    if df.empty or len(df) < 10:
        return {
            'success': False,
            'message': 'Insufficient data. At least 10 historical records are required to train a machine learning model.',
            'records_count': len(df) if not df.empty else 0
        }

    # Aggregate daily
    daily = df.groupby('date').agg({
        'revenue': 'sum',
        'spend': 'sum',
        'clicks': 'sum',
        'conversions': 'sum',
        'customers': 'sum'
    }).reset_index().sort_values('date')

    if len(daily) < 7:
        return {
            'success': False,
            'message': f'Only {len(daily)} unique dates found. At least 7 distinct days are required for forecasting.',
            'records_count': len(daily)
        }

    daily['day_of_week'] = daily['date'].dt.dayofweek
    daily['day_index'] = (daily['date'] - daily['date'].min()).dt.days

    # Feature matrix X and target y
    features = ['day_index', 'spend', 'day_of_week']
    X = daily[features]
    y = daily['revenue']

    # Train-test split
    test_size = 0.2 if len(daily) >= 15 else 0.15
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, shuffle=False)

    # Train model
    model = LinearRegression()
    model.fit(X_train, y_train)

    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)

    # Evaluate metrics
    r2 = float(r2_score(y_test, y_pred_test)) if len(y_test) > 1 else 0.0
    mae = float(mean_absolute_error(y_test, y_pred_test))
    rmse = float(root_mean_squared_error(y_test, y_pred_test))

    # Historical data points for chart
    historical_dates = daily['date'].dt.strftime('%Y-%m-%d').tolist()
    historical_actual = [round(float(v), 2) for v in daily['revenue']]
    full_pred = model.predict(X)
    historical_predicted = [round(max(0.0, float(v)), 2) for v in full_pred]

    # Future forecast for next 14 days
    last_date = daily['date'].max()
    avg_recent_spend = float(daily['spend'].tail(7).mean())
    last_day_index = int(daily['day_index'].max())

    forecast_dates = []
    forecast_revenues = []

    for i in range(1, 15):
        future_date = last_date + timedelta(days=i)
        future_features = pd.DataFrame([{
            'day_index': last_day_index + i,
            'spend': avg_recent_spend,
            'day_of_week': future_date.dayofweek
        }])
        pred_rev = float(model.predict(future_features)[0])
        forecast_dates.append(future_date.strftime('%Y-%m-%d'))
        forecast_revenues.append(round(max(0.0, pred_rev), 2))

    # Plain language explanation
    spend_coef = float(model.coef_[1])
    trend_coef = float(model.coef_[0])

    explanation_parts = []
    if r2 >= 0.7:
        qual = "high accuracy and strong predictive power"
    elif r2 >= 0.4:
        qual = "moderate accuracy, indicating notable correlations with spending trends"
    else:
        qual = "low predictive confidence due to high day-to-day variance or non-linear effects"

    explanation_parts.append(
        f"The regression model achieved an R² score of {r2:.3f} on out-of-sample test data, representing {qual}."
    )
    explanation_parts.append(
        f"On average, the model's predictions deviate from actual revenue by ${mae:.2f} (MAE)."
    )
    if spend_coef > 0:
        explanation_parts.append(
            f"Model coefficients indicate that every additional $1.00 of marketing spend contributes approximately ${spend_coef:.2f} in expected incremental revenue."
        )
    else:
        explanation_parts.append(
            "Model coefficients indicate revenue has weak linear elasticity with direct daily spend."
        )

    if trend_coef > 0:
        explanation_parts.append(
            f"Underlying sales exhibit an upward organic daily trajectory of +${trend_coef:.2f}/day."
        )
    elif trend_coef < 0:
        explanation_parts.append(
            f"Underlying sales show a slight downward drift of -${abs(trend_coef):.2f}/day."
        )

    return {
        'success': True,
        'metrics': {
            'r2_score': round(r2, 3),
            'mae': round(mae, 2),
            'rmse': round(rmse, 2),
            'train_size': len(X_train),
            'test_size': len(X_test),
            'spend_coefficient': round(spend_coef, 2),
            'trend_coefficient': round(trend_coef, 2)
        },
        'chart_data': {
            'historical_dates': historical_dates,
            'historical_actual': historical_actual,
            'historical_predicted': historical_predicted,
            'forecast_dates': forecast_dates,
            'forecast_revenue': forecast_revenues
        },
        'explanation': " ".join(explanation_parts),
        'avg_daily_spend': round(avg_recent_spend, 2)
    }


def simulate_budget_scenario(df, new_spend_amount):
    """
    Simulates estimated revenue, conversions, and ROAS given a target daily spend amount.
    """
    if df.empty or len(df) < 10:
        return None

    daily = df.groupby('date').agg({
        'revenue': 'sum',
        'spend': 'sum',
        'conversions': 'sum'
    }).reset_index()

    features = ['spend']
    X = daily[features]
    y_rev = daily['revenue']
    y_conv = daily['conversions']

    rev_model = LinearRegression()
    rev_model.fit(X, y_rev)

    conv_model = LinearRegression()
    conv_model.fit(X, y_conv)

    input_df = pd.DataFrame([{'spend': float(new_spend_amount)}])
    pred_revenue = max(0.0, float(rev_model.predict(input_df)[0]))
    pred_conversions = max(0, int(round(conv_model.predict(input_df)[0])))
    pred_roas = (pred_revenue / float(new_spend_amount)) if float(new_spend_amount) > 0 else 0.0

    return {
        'target_spend': round(float(new_spend_amount), 2),
        'predicted_revenue': round(pred_revenue, 2),
        'predicted_conversions': pred_conversions,
        'predicted_roas': round(pred_roas, 2),
        'predicted_profit': round(pred_revenue - float(new_spend_amount), 2)
    }

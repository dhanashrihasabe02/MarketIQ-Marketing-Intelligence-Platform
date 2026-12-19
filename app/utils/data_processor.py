import os
import pandas as pd
import numpy as np
from datetime import datetime
from app.extensions import db
from app.models import BusinessRecord, Dataset

# Standard column aliases mapping
COLUMN_ALIASES = {
    'date': ['date', 'day', 'timestamp', 'transaction_date', 'period'],
    'campaign': ['campaign', 'campaign_name', 'campaignname', 'ad_campaign'],
    'channel': ['channel', 'marketing_channel', 'platform', 'source', 'medium'],
    'spend': ['spend', 'cost', 'marketing_spend', 'ad_spend', 'total_spend', 'budget_spent'],
    'impressions': ['impressions', 'views', 'ad_impressions'],
    'clicks': ['clicks', 'ad_clicks', 'total_clicks'],
    'conversions': ['conversions', 'orders', 'sales_count', 'transactions', 'purchases'],
    'revenue': ['revenue', 'sales', 'total_revenue', 'sales_amount', 'income'],
    'customers': ['customers', 'new_customers', 'acquired_customers', 'users', 'leads']
}

REQUIRED_CANONICAL_COLUMNS = ['date', 'campaign', 'channel', 'spend', 'impressions', 'clicks', 'conversions', 'revenue', 'customers']


def clean_currency_or_numeric(val):
    """Cleans numeric values that might contain currency symbols, commas, or spaces."""
    if pd.isna(val):
        return 0.0
    if isinstance(val, (int, float)):
        return float(val) if not np.isnan(val) else 0.0
    val_str = str(val).strip().replace('$', '').replace('€', '').replace('£', '').replace(',', '').strip()
    try:
        return float(val_str)
    except (ValueError, TypeError):
        return 0.0


def map_columns(df):
    """
    Maps varied column names in the uploaded DataFrame to canonical column names.
    Returns (mapped_df, missing_columns).
    """
    mapped_df = df.copy()
    current_cols = {str(col).strip().lower(): col for col in df.columns}
    rename_dict = {}

    for canonical, aliases in COLUMN_ALIASES.items():
        found = None
        for alias in aliases:
            if alias in current_cols:
                found = current_cols[alias]
                break
        if found:
            rename_dict[found] = canonical

    mapped_df.rename(columns=rename_dict, inplace=True)
    
    missing = [col for col in REQUIRED_CANONICAL_COLUMNS if col not in mapped_df.columns]
    return mapped_df, missing


def process_dataset_file(file_path, original_filename, user):
    """
    Loads, cleans, validates, and commits an uploaded dataset into the database.
    Returns (success, message_or_dataset, summary_info).
    """
    ext = os.path.splitext(original_filename)[1].lower()

    try:
        if ext == '.csv':
            # Attempt UTF-8, then fallback to ISO-8859-1 / latin1
            try:
                df = pd.read_csv(file_path, encoding='utf-8')
            except UnicodeDecodeError:
                df = pd.read_csv(file_path, encoding='latin1')
        elif ext in ('.xlsx', '.xls'):
            df = pd.read_excel(file_path)
        else:
            return False, f"Unsupported file extension: {ext}", {}
    except Exception as e:
        return False, f"Failed to parse file: {str(e)}", {}

    if df.empty:
        return False, "The uploaded file contains no data rows.", {}

    # Map column names
    mapped_df, missing = map_columns(df)
    if missing:
        readable_missing = ", ".join([col.capitalize() for col in missing])
        return False, f"Missing required columns in dataset: {readable_missing}. Please ensure your file includes: {', '.join([c.capitalize() for c in REQUIRED_CANONICAL_COLUMNS])}.", {}

    initial_row_count = len(mapped_df)

    # Clean dates
    mapped_df['date'] = pd.to_datetime(mapped_df['date'], errors='coerce')
    valid_date_mask = mapped_df['date'].notna()
    invalid_dates_count = int((~valid_date_mask).sum())
    mapped_df = mapped_df[valid_date_mask].copy()

    if mapped_df.empty:
        return False, "No valid dates found in the Date column. Please ensure dates are formatted as YYYY-MM-DD or MM/DD/YYYY.", {}

    # Clean text columns
    mapped_df['campaign'] = mapped_df['campaign'].fillna('General').astype(str).str.strip()
    mapped_df['channel'] = mapped_df['channel'].fillna('Direct').astype(str).str.strip()

    # Clean numeric columns
    numeric_cols = ['spend', 'impressions', 'clicks', 'conversions', 'revenue', 'customers']
    for col in numeric_cols:
        mapped_df[col] = mapped_df[col].apply(clean_currency_or_numeric)
        # Ensure non-negative
        mapped_df[col] = mapped_df[col].apply(lambda x: max(0.0, float(x)))

    # Convert integer counts
    int_cols = ['impressions', 'clicks', 'conversions', 'customers']
    for col in int_cols:
        mapped_df[col] = mapped_df[col].astype(int)

    # Duplicate detection: duplicates across date, campaign, channel
    duplicate_count = int(mapped_df.duplicated(subset=['date', 'campaign', 'channel']).sum())
    if duplicate_count > 0:
        # Group duplicates by summing metrics
        mapped_df = mapped_df.groupby(['date', 'campaign', 'channel'], as_index=False)[numeric_cols].sum()

    final_row_count = len(mapped_df)

    # Deactivate previous active datasets for this user
    Dataset.query.filter_by(user_id=user.id, is_active=True).update({'is_active': False})

    file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0

    dataset = Dataset(
        user_id=user.id,
        filename=os.path.basename(file_path),
        original_filename=original_filename,
        file_size=file_size,
        row_count=final_row_count,
        is_active=True
    )
    db.session.add(dataset)
    db.session.flush()  # get dataset.id

    # Bulk insert BusinessRecords for efficiency
    records_to_insert = []
    for _, row in mapped_df.iterrows():
        records_to_insert.append(
            BusinessRecord(
                dataset_id=dataset.id,
                user_id=user.id,
                date=row['date'].date(),
                campaign=str(row['campaign']),
                channel=str(row['channel']),
                spend=float(row['spend']),
                impressions=int(row['impressions']),
                clicks=int(row['clicks']),
                conversions=int(row['conversions']),
                revenue=float(row['revenue']),
                customers=int(row['customers'])
            )
        )

    db.session.bulk_save_objects(records_to_insert)
    db.session.commit()

    summary_info = {
        'initial_rows': initial_row_count,
        'final_rows': final_row_count,
        'duplicates_merged': duplicate_count,
        'invalid_dates_dropped': invalid_dates_count,
        'total_revenue': float(mapped_df['revenue'].sum()),
        'total_spend': float(mapped_df['spend'].sum()),
        'date_min': mapped_df['date'].min().strftime('%Y-%m-%d'),
        'date_max': mapped_df['date'].max().strftime('%Y-%m-%d')
    }

    return True, dataset, summary_info

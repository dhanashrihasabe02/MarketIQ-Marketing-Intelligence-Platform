import os
import shutil
from flask import (
    Blueprint, render_template, redirect, url_for, flash,
    request, send_file, current_app, abort
)
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Dataset, BusinessRecord, ActivityLog
from app.datasets.forms import UploadDatasetForm
from app.utils.security import (
    validate_file_security,
    generate_safe_filename,
    get_client_ip
)
from app.utils.data_processor import process_dataset_file

datasets_bp = Blueprint('datasets', __name__)


@datasets_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    form = UploadDatasetForm()
    user_datasets = Dataset.query.filter_by(user_id=current_user.id).order_by(Dataset.uploaded_at.desc()).all()

    if form.validate_on_submit():
        file = form.dataset_file.data
        is_valid, error_msg = validate_file_security(
            file, max_size_bytes=current_app.config['MAX_CONTENT_LENGTH']
        )
        if not is_valid:
            flash(error_msg, 'danger')
            return redirect(url_for('datasets.index'))

        safe_name = generate_safe_filename(file.filename)
        upload_dir = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, safe_name)

        try:
            file.save(file_path)
        except Exception as e:
            flash(f"Error saving uploaded file: {str(e)}", 'danger')
            return redirect(url_for('datasets.index'))

        # Process, clean and commit data
        success, result, summary = process_dataset_file(file_path, file.filename, current_user)
        if success:
            ActivityLog.log(
                action="DATASET_UPLOADED",
                user_id=current_user.id,
                ip_address=get_client_ip(request),
                details=f"Uploaded {file.filename} ({summary['final_rows']} records, ${summary['total_revenue']:,.2f} revenue)"
            )
            flash(
                f"Dataset '{file.filename}' processed successfully! "
                f"Imported {summary['final_rows']} records ({summary['duplicates_merged']} duplicates merged).",
                'success'
            )
            return redirect(url_for('dashboard.index'))
        else:
            # Clean up uploaded file if processing failed
            if os.path.exists(file_path):
                os.remove(file_path)
            flash(f"Data validation failed: {result}", 'danger')

    return render_template(
        'datasets/index.html',
        form=form,
        datasets=user_datasets
    )


@datasets_bp.route('/select/<int:dataset_id>', methods=['POST'])
@login_required
def select(dataset_id):
    # Verify ownership
    dataset = Dataset.query.filter_by(id=dataset_id, user_id=current_user.id).first_or_404()

    # Deactivate other datasets for this user
    Dataset.query.filter_by(user_id=current_user.id).update({'is_active': False})
    dataset.is_active = True
    db.session.commit()

    ActivityLog.log(
        action="DATASET_ACTIVATED",
        user_id=current_user.id,
        ip_address=get_client_ip(request),
        details=f"User activated dataset: {dataset.original_filename}"
    )

    flash(f"Switched active dataset to '{dataset.original_filename}'.", 'info')
    return redirect(url_for('dashboard.index'))


@datasets_bp.route('/delete/<int:dataset_id>', methods=['POST'])
@login_required
def delete(dataset_id):
    # Verify ownership
    dataset = Dataset.query.filter_by(id=dataset_id, user_id=current_user.id).first_or_404()
    dataset_name = dataset.original_filename

    # Delete physical file from uploads folder if it exists
    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], dataset.filename)
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception:
            pass

    # Cascades will delete all associated BusinessRecords
    db.session.delete(dataset)
    db.session.commit()

    # If this was active, activate the next most recent dataset if available
    remaining = Dataset.query.filter_by(user_id=current_user.id).order_by(Dataset.uploaded_at.desc()).first()
    if remaining:
        remaining.is_active = True
        db.session.commit()

    ActivityLog.log(
        action="DATASET_DELETED",
        user_id=current_user.id,
        ip_address=get_client_ip(request),
        details=f"Deleted dataset {dataset_name}"
    )

    flash(f"Dataset '{dataset_name}' and all its business records have been removed.", 'success')
    return redirect(url_for('datasets.index'))


@datasets_bp.route('/load-sample', methods=['POST'])
@login_required
def load_sample():
    """Loads the pre-packaged sample dataset into the current user's workspace."""
    sample_path = os.path.join(current_app.root_path, '..', 'sample_data', 'sample_marketing_data.csv')
    if not os.path.exists(sample_path):
        sample_path = os.path.join(current_app.root_path, '..', 'sample_data.csv')

    if not os.path.exists(sample_path):
        flash("Sample data file not found on the server.", 'danger')
        return redirect(url_for('datasets.index'))

    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)
    safe_name = generate_safe_filename('sample_marketing_data.csv')
    dest_path = os.path.join(upload_dir, safe_name)

    shutil.copyfile(sample_path, dest_path)

    success, result, summary = process_dataset_file(dest_path, 'Sample Marketing Intelligence Dataset.csv', current_user)
    if success:
        ActivityLog.log(
            action="SAMPLE_DATA_LOADED",
            user_id=current_user.id,
            ip_address=get_client_ip(request),
            details=f"Loaded default sample marketing dataset ({summary['final_rows']} records)"
        )
        flash(
            f"Sample dataset loaded successfully! ({summary['final_rows']} records across multiple channels). "
            f"You can now explore the dashboard, predictions, recommendations, and AI chatbot.",
            'success'
        )
        return redirect(url_for('dashboard.index'))
    else:
        flash(f"Failed to load sample dataset: {result}", 'danger')
        return redirect(url_for('datasets.index'))


@datasets_bp.route('/sample-csv', methods=['GET'])
def download_sample_csv():
    sample_path = os.path.join(current_app.root_path, '..', 'sample_data', 'sample_marketing_data.csv')
    if not os.path.exists(sample_path):
        sample_path = os.path.join(current_app.root_path, '..', 'sample_data.csv')

    if not os.path.exists(sample_path):
        abort(404)

    return send_file(
        sample_path,
        mimetype='text/csv',
        as_attachment=True,
        download_name='sample_marketing_intelligence_data.csv'
    )

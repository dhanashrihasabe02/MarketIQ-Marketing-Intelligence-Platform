from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app.extensions import db
from app.models import User, Dataset, BusinessRecord, ActivityLog
from app.utils.decorators import admin_required
from app.utils.security import get_client_ip

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/')
@login_required
@admin_required
def index():
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    admin_users = User.query.filter_by(is_admin=True).count()
    total_datasets = Dataset.query.count()
    total_records = BusinessRecord.query.count()
    recent_logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(15).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(8).all()

    stats = {
        'total_users': total_users,
        'active_users': active_users,
        'admin_users': admin_users,
        'total_datasets': total_datasets,
        'total_records': total_records
    }

    return render_template(
        'admin/index.html',
        stats=stats,
        recent_logs=recent_logs,
        recent_users=recent_users
    )


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    search_query = request.args.get('q', '').strip().lower()
    page = request.args.get('page', 1, type=int)

    query = User.query
    if search_query:
        query = query.filter(
            (User.username.ilike(f"%{search_query}%")) |
            (User.email.ilike(f"%{search_query}%")) |
            (User.full_name.ilike(f"%{search_query}%"))
        )

    users_list = query.order_by(User.created_at.desc()).all()

    return render_template(
        'admin/users.html',
        users=users_list,
        search_query=search_query
    )


@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@login_required
@admin_required
def toggle_user_status(user_id):
    if user_id == current_user.id:
        flash("You cannot deactivate your own administrative account.", 'warning')
        return redirect(url_for('admin.users'))

    user = db.get_or_404(User, user_id)
    user.is_active = not user.is_active
    db.session.commit()

    action_label = "ACTIVATED" if user.is_active else "DEACTIVATED"
    ActivityLog.log(
        action=f"ADMIN_USER_{action_label}",
        user_id=current_user.id,
        ip_address=get_client_ip(request),
        details=f"Admin {current_user.username} {action_label.lower()} user account: {user.username}"
    )

    flash(f"User account '{user.username}' has been {action_label.lower()}.", 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/<int:user_id>/toggle-admin', methods=['POST'])
@login_required
@admin_required
def toggle_admin_role(user_id):
    if user_id == current_user.id:
        flash("You cannot revoke your own administrative privileges.", 'warning')
        return redirect(url_for('admin.users'))

    user = db.get_or_404(User, user_id)
    user.is_admin = not user.is_admin
    db.session.commit()

    role_label = "promoted to Administrator" if user.is_admin else "demoted to Standard User"
    ActivityLog.log(
        action="ADMIN_ROLE_CHANGED",
        user_id=current_user.id,
        ip_address=get_client_ip(request),
        details=f"Admin {current_user.username} changed {user.username}'s role: {role_label}"
    )

    flash(f"User '{user.username}' {role_label}.", 'success')
    return redirect(url_for('admin.users'))


@admin_bp.route('/logs')
@login_required
@admin_required
def logs():
    filter_action = request.args.get('action', '').strip()
    query = ActivityLog.query
    if filter_action:
        query = query.filter(ActivityLog.action.ilike(f"%{filter_action}%"))

    logs_list = query.order_by(ActivityLog.timestamp.desc()).limit(100).all()

    return render_template(
        'admin/logs.html',
        logs=logs_list,
        filter_action=filter_action
    )

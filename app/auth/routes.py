from flask import Blueprint, render_template, redirect, url_for, flash, request, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db, limiter
from app.models import User, ActivityLog
from app.auth.forms import (
    RegisterForm,
    LoginForm,
    ForgotPasswordForm,
    ResetPasswordForm,
    ProfileForm,
    ChangePasswordForm
)
from app.utils.security import (
    generate_reset_token,
    verify_reset_token,
    get_client_ip
)

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    form = RegisterForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip().lower(),
            email=form.email.data.strip().lower(),
            full_name=form.full_name.data.strip(),
            is_admin=False,
            is_active=True
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        # Log registration
        ActivityLog.log(
            action="USER_REGISTERED",
            user_id=user.id,
            ip_address=get_client_ip(request),
            user_agent=request.user_agent.string[:255] if request.user_agent else None,
            details=f"New user registered: {user.username} ({user.email})"
        )

        flash('Your account has been successfully created! You can now log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("15 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    form = LoginForm()
    if form.validate_on_submit():
        login_input = form.login_id.data.strip().lower()
        password = form.password.data

        # Find user by email or username
        user = User.query.filter(
            (User.email == login_input) | (User.username == login_input)
        ).first()

        ip = get_client_ip(request)
        ua = request.user_agent.string[:255] if request.user_agent else None

        if user:
            # Check if account is locked due to too many failed attempts
            if user.is_locked():
                ActivityLog.log(
                    action="LOGIN_BLOCKED_LOCKOUT",
                    user_id=user.id,
                    ip_address=ip,
                    user_agent=ua,
                    details=f"Login attempt on locked account {user.username}"
                )
                flash('Your account is temporarily locked due to multiple consecutive failed login attempts. Please try again later or reset your password.', 'danger')
                return render_template('auth/login.html', form=form)

            # Check if account is deactivated by an admin
            if not user.is_active:
                ActivityLog.log(
                    action="LOGIN_BLOCKED_DEACTIVATED",
                    user_id=user.id,
                    ip_address=ip,
                    user_agent=ua,
                    details=f"Login attempt on deactivated account {user.username}"
                )
                flash('This account has been deactivated. Please contact an administrator.', 'danger')
                return render_template('auth/login.html', form=form)

            # Verify password
            if user.check_password(password):
                user.reset_failed_logins()
                login_user(user, remember=form.remember_me.data)

                # Regenerate session to protect against session fixation
                session.regenerate = True

                ActivityLog.log(
                    action="USER_LOGIN_SUCCESS",
                    user_id=user.id,
                    ip_address=ip,
                    user_agent=ua,
                    details=f"Successful authentication for {user.username}"
                )

                flash(f'Welcome back, {user.full_name}!', 'success')
                next_page = request.args.get('next')
                if not next_page or not next_page.startswith('/'):
                    next_page = url_for('dashboard.index')
                return redirect(next_page)
            else:
                user.increment_failed_logins()
                ActivityLog.log(
                    action="USER_LOGIN_FAILED_PASSWORD",
                    user_id=user.id,
                    ip_address=ip,
                    user_agent=ua,
                    details=f"Invalid password for {user.username} (Failed attempts: {user.failed_login_attempts})"
                )
        else:
            ActivityLog.log(
                action="USER_LOGIN_FAILED_NOT_FOUND",
                ip_address=ip,
                user_agent=ua,
                details=f"Attempted login with non-existent user identifier: {login_input}"
            )

        flash('Invalid email/username or password. Please try again.', 'danger')

    return render_template('auth/login.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    ActivityLog.log(
        action="USER_LOGOUT",
        user_id=current_user.id,
        ip_address=get_client_ip(request),
        user_agent=request.user_agent.string[:255] if request.user_agent else None,
        details=f"User {current_user.username} logged out"
    )
    logout_user()
    session.clear()
    flash('You have been safely logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
@limiter.limit("10 per hour")
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    form = ForgotPasswordForm()
    reset_link = None

    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()

        if user and user.is_active:
            token = generate_reset_token(user, expires_in_minutes=60)
            reset_link = url_for('auth.reset_password', token=token, _external=True)

            ActivityLog.log(
                action="PASSWORD_RESET_REQUESTED",
                user_id=user.id,
                ip_address=get_client_ip(request),
                user_agent=request.user_agent.string[:255] if request.user_agent else None,
                details=f"Password reset token generated for {user.username}"
            )

        # Constant message preventing user enumeration
        flash('If an account associated with that email exists, reset instructions have been generated.', 'info')
        return render_template('auth/forgot_password.html', form=form, reset_link=reset_link)

    return render_template('auth/forgot_password.html', form=form, reset_link=None)


@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    user, token_record = verify_reset_token(token)
    if not user or not token_record:
        flash('This password reset link is invalid or has expired. Please request a new one.', 'danger')
        return redirect(url_for('auth.forgot_password'))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        user.reset_failed_logins()
        token_record.used = True
        db.session.commit()

        ActivityLog.log(
            action="PASSWORD_RESET_COMPLETED",
            user_id=user.id,
            ip_address=get_client_ip(request),
            user_agent=request.user_agent.string[:255] if request.user_agent else None,
            details=f"Password reset successful for {user.username}"
        )

        flash('Your password has been successfully updated! You can now log in with your new password.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/reset_password.html', form=form)


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    profile_form = ProfileForm(prefix="profile")
    password_form = ChangePasswordForm(prefix="password")

    if request.method == 'GET':
        profile_form.full_name.data = current_user.full_name

    if 'profile-submit' in request.form and profile_form.validate_on_submit():
        current_user.full_name = profile_form.full_name.data.strip()
        db.session.commit()
        ActivityLog.log(
            action="PROFILE_UPDATED",
            user_id=current_user.id,
            ip_address=get_client_ip(request),
            details=f"Profile name updated to {current_user.full_name}"
        )
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('auth.profile'))

    if 'password-submit' in request.form and password_form.validate_on_submit():
        if not current_user.check_password(password_form.current_password.data):
            flash('Current password is incorrect.', 'danger')
        else:
            current_user.set_password(password_form.new_password.data)
            db.session.commit()
            ActivityLog.log(
                action="PASSWORD_CHANGED",
                user_id=current_user.id,
                ip_address=get_client_ip(request),
                details=f"User {current_user.username} changed account password"
            )
            flash('Password changed successfully!', 'success')
            return redirect(url_for('auth.profile'))

    return render_template(
        'auth/profile.html',
        profile_form=profile_form,
        password_form=password_form
    )

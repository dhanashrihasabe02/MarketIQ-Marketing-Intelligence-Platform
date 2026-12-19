import re
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Regexp
from app.models import User
from app.utils.security import is_strong_password


class RegisterForm(FlaskForm):
    full_name = StringField('Full Name', validators=[
        DataRequired(message="Please provide your full name."),
        Length(min=2, max=100, message="Full name must be between 2 and 100 characters.")
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message="Please provide a valid email address."),
        Email(message="Invalid email address format."),
        Length(max=120)
    ])
    username = StringField('Username', validators=[
        DataRequired(message="Please choose a username."),
        Length(min=3, max=64, message="Username must be between 3 and 64 characters."),
        Regexp(r'^[A-Za-z0-9_.]+$', message="Username may only contain letters, numbers, dots, and underscores.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required.")
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo('password', message="Passwords do not match.")
    ])
    submit = SubmitField('Create Account')

    def validate_email(self, field):
        user = User.query.filter_by(email=field.data.strip().lower()).first()
        if user:
            raise ValidationError("An account with this email address already exists.")

    def validate_username(self, field):
        user = User.query.filter_by(username=field.data.strip().lower()).first()
        if user:
            raise ValidationError("This username is already taken. Please choose another.")

    def validate_password(self, field):
        is_strong, msg = is_strong_password(field.data)
        if not is_strong:
            raise ValidationError(msg)


class LoginForm(FlaskForm):
    login_id = StringField('Email or Username', validators=[
        DataRequired(message="Please enter your email address or username.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Please enter your password.")
    ])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


class ForgotPasswordForm(FlaskForm):
    email = StringField('Email Address', validators=[
        DataRequired(message="Please enter your registered email address."),
        Email(message="Invalid email address format.")
    ])
    submit = SubmitField('Send Password Reset Link')


class ResetPasswordForm(FlaskForm):
    password = PasswordField('New Password', validators=[
        DataRequired(message="Please enter a new password.")
    ])
    confirm_password = PasswordField('Confirm New Password', validators=[
        DataRequired(message="Please confirm your new password."),
        EqualTo('password', message="Passwords do not match.")
    ])
    submit = SubmitField('Reset Password')

    def validate_password(self, field):
        is_strong, msg = is_strong_password(field.data)
        if not is_strong:
            raise ValidationError(msg)


class ProfileForm(FlaskForm):
    full_name = StringField('Full Name', validators=[
        DataRequired(message="Full name is required."),
        Length(min=2, max=100)
    ])
    submit = SubmitField('Save Profile Changes')


class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[
        DataRequired(message="Current password is required.")
    ])
    new_password = PasswordField('New Password', validators=[
        DataRequired(message="New password is required.")
    ])
    confirm_new_password = PasswordField('Confirm New Password', validators=[
        DataRequired(message="Please confirm your new password."),
        EqualTo('new_password', message="New passwords do not match.")
    ])
    submit = SubmitField('Update Password')

    def validate_new_password(self, field):
        is_strong, msg = is_strong_password(field.data)
        if not is_strong:
            raise ValidationError(msg)

from app.extensions import db
from app.models import User
from app.utils.security import generate_reset_token, verify_reset_token


def test_registration_success(client, app):
    response = client.post('/auth/register', data={
        'full_name': 'Test User',
        'email': 'testuser@example.com',
        'username': 'testuser',
        'password': 'StrongPassword123!',
        'confirm_password': 'StrongPassword123!'
    }, follow_redirects=True)

    assert response.status_code == 200
    with app.app_context():
        user = User.query.filter_by(username='testuser').first()
        assert user is not None
        assert user.email == 'testuser@example.com'
        assert user.password_hash != 'StrongPassword123!'
        assert user.check_password('StrongPassword123!')


def test_registration_duplicate_email(client, normal_user):
    response = client.post('/auth/register', data={
        'full_name': 'Duplicate Email',
        'email': normal_user.email,
        'username': 'newuser123',
        'password': 'StrongPassword123!',
        'confirm_password': 'StrongPassword123!'
    })
    assert b"An account with this email address already exists." in response.data


def test_registration_duplicate_username(client, normal_user):
    response = client.post('/auth/register', data={
        'full_name': 'Duplicate User',
        'email': 'different@example.com',
        'username': normal_user.username,
        'password': 'StrongPassword123!',
        'confirm_password': 'StrongPassword123!'
    })
    assert b"This username is already taken." in response.data


def test_registration_weak_password(client):
    response = client.post('/auth/register', data={
        'full_name': 'Weak Password',
        'email': 'weak@example.com',
        'username': 'weakuser',
        'password': 'weak',
        'confirm_password': 'weak'
    })
    assert b"Password must be at least 8 characters long" in response.data


def test_login_success_and_logout(client, normal_user):
    # Login
    response = client.post('/auth/login', data={
        'login_id': normal_user.username,
        'password': 'Password123!'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Welcome back" in response.data

    # Logout
    logout_resp = client.get('/auth/logout', follow_redirects=True)
    assert logout_resp.status_code == 200
    assert b"You have been safely logged out" in logout_resp.data


def test_login_failed_password_and_lockout(client, normal_user, app):
    # 4 failed attempts
    for _ in range(4):
        client.post('/auth/login', data={
            'login_id': normal_user.username,
            'password': 'WrongPassword123!'
        })
    with app.app_context():
        u = db.session.get(User, normal_user.id)
        assert u.failed_login_attempts == 4
        assert not u.is_locked()

    # 5th failed attempt locks out
    resp = client.post('/auth/login', data={
        'login_id': normal_user.username,
        'password': 'WrongPassword123!'
    }, follow_redirects=True)
    with app.app_context():
        u = db.session.get(User, normal_user.id)
        assert u.failed_login_attempts >= 5
        assert u.is_locked()

    # Next attempt triggers lockout notification
    resp2 = client.post('/auth/login', data={
        'login_id': normal_user.username,
        'password': 'Password123!'
    }, follow_redirects=True)
    assert b"locked due to multiple consecutive failed login attempts" in resp2.data


def test_forgot_password_generic_response(client):
    # Submit non-existent email
    response = client.post('/auth/forgot-password', data={
        'email': 'nonexistent@example.com'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"reset instructions have been generated" in response.data


def test_password_reset_flow(client, normal_user, app):
    with app.app_context():
        u = db.session.get(User, normal_user.id)
        raw_token = generate_reset_token(u)
        assert raw_token is not None

    # Reset password with token
    reset_resp = client.post(f'/auth/reset-password/{raw_token}', data={
        'password': 'BrandNewPassword999!',
        'confirm_password': 'BrandNewPassword999!'
    }, follow_redirects=True)
    assert reset_resp.status_code == 200
    assert b"Your password has been successfully updated" in reset_resp.data

    # Old password no longer works
    with app.app_context():
        u = db.session.get(User, normal_user.id)
        assert not u.check_password('Password123!')
        assert u.check_password('BrandNewPassword999!')

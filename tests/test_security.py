from app import create_app
from app.utils.security import generate_safe_filename


def test_unauthorized_dashboard_access(client):
    response = client.get('/dashboard/', follow_redirects=False)
    assert response.status_code == 302
    assert '/auth/login' in response.headers['Location']


def test_admin_access_restricted_for_normal_user(auth_client):
    response = auth_client.get('/admin/')
    assert response.status_code == 403


def test_admin_access_granted_for_admin_user(admin_client):
    response = admin_client.get('/admin/')
    assert response.status_code == 200
    assert b"Administrator Dashboard" in response.data


def test_security_headers_present(client):
    response = client.get('/')
    assert response.headers.get('X-Content-Type-Options') == 'nosniff'
    assert response.headers.get('X-Frame-Options') == 'DENY'
    assert 'Content-Security-Policy' in response.headers


def test_csrf_protection_enforced():
    # Create an app instance with CSRF strictly enabled
    csrf_app = create_app('testing')
    csrf_app.config['WTF_CSRF_ENABLED'] = True
    test_client = csrf_app.test_client()

    # Attempt POST without CSRF token
    resp = test_client.post('/auth/login', data={'login_id': 'admin', 'password': '123'})
    assert resp.status_code == 400


def test_path_traversal_filename_sanitization():
    dangerous_filename = "../../../etc/passwd.csv"
    safe = generate_safe_filename(dangerous_filename)
    assert ".." not in safe
    assert "/" not in safe
    assert "\\" not in safe
    assert safe.endswith(".csv")

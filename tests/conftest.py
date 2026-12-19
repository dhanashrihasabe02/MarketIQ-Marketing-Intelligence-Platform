import pytest
import io
import os
from datetime import date
from app import create_app
from app.extensions import db
from app.models import User, Dataset, BusinessRecord, ChatHistory


@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def normal_user(app):
    user = User(
        username='johndoe',
        email='john@example.com',
        full_name='John Doe',
        is_admin=False,
        is_active=True
    )
    user.set_password('Password123!')
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def second_user(app):
    user = User(
        username='alice',
        email='alice@example.com',
        full_name='Alice Smith',
        is_admin=False,
        is_active=True
    )
    user.set_password('Password123!')
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def admin_user(app):
    admin = User(
        username='adminboss',
        email='admin@example.com',
        full_name='Admin Boss',
        is_admin=True,
        is_active=True
    )
    admin.set_password('AdminSecure123!')
    db.session.add(admin)
    db.session.commit()
    return admin


@pytest.fixture
def auth_client(client, normal_user):
    client.post('/auth/login', data={
        'login_id': normal_user.username,
        'password': 'Password123!'
    })
    return client


@pytest.fixture
def admin_client(client, admin_user):
    client.post('/auth/login', data={
        'login_id': admin_user.username,
        'password': 'AdminSecure123!'
    })
    return client


@pytest.fixture
def sample_dataset(app, normal_user):
    dataset = Dataset(
        user_id=normal_user.id,
        filename='test_dataset.csv',
        original_filename='Test Dataset.csv',
        file_size=1024,
        row_count=12,
        is_active=True
    )
    db.session.add(dataset)
    db.session.flush()

    for i in range(1, 13):
        day_date = date(2024, 1, i)
        rec1 = BusinessRecord(
            dataset_id=dataset.id,
            user_id=normal_user.id,
            date=day_date,
            campaign='Search Growth',
            channel='Google Ads',
            spend=100.0 + (i * 5),
            impressions=3000 + (i * 100),
            clicks=250 + (i * 10),
            conversions=20 + i,
            revenue=800.0 + (i * 50),
            customers=18 + i
        )
        rec2 = BusinessRecord(
            dataset_id=dataset.id,
            user_id=normal_user.id,
            date=day_date,
            campaign='Social Viral',
            channel='Facebook Ads',
            spend=50.0 + (i * 2),
            impressions=5000 + (i * 200),
            clicks=180 + (i * 5),
            conversions=10 + i,
            revenue=350.0 + (i * 20),
            customers=9 + i
        )
        db.session.add_all([rec1, rec2])

    db.session.commit()
    return dataset

import io
from app.models import Dataset, BusinessRecord


def test_file_upload_disallowed_extension(auth_client):
    data = {
        'dataset_file': (io.BytesIO(b"binary malicious content"), 'exploit.exe')
    }
    response = auth_client.post('/datasets/', data=data, content_type='multipart/form-data', follow_redirects=True)
    assert b"Only .csv, .xlsx, or .xls files are allowed" in response.data or b"Invalid file format" in response.data


def test_valid_csv_upload_and_record_creation(auth_client, app, normal_user):
    csv_content = (
        "Date,Campaign,Channel,Spend,Impressions,Clicks,Conversions,Revenue,Customers\n"
        "2024-01-01,Test Brand,Google Ads,100,5000,400,30,1200,25\n"
        "2024-01-02,Test Retarget,Facebook Ads,80,6000,350,20,900,18\n"
    )
    data = {
        'dataset_file': (io.BytesIO(csv_content.encode('utf-8')), 'my_campaigns.csv')
    }
    response = auth_client.post('/datasets/', data=data, content_type='multipart/form-data', follow_redirects=True)
    assert response.status_code == 200

    with app.app_context():
        dataset = Dataset.query.filter_by(user_id=normal_user.id, original_filename='my_campaigns.csv').first()
        assert dataset is not None
        assert dataset.row_count == 2
        assert dataset.is_active is True

        records = BusinessRecord.query.filter_by(dataset_id=dataset.id).all()
        assert len(records) == 2
        assert records[0].campaign == 'Test Brand'
        assert records[0].revenue == 1200.0


def test_upload_missing_columns(auth_client):
    # CSV missing 'Revenue' and 'Customers'
    csv_content = (
        "Date,Campaign,Channel,Spend,Impressions,Clicks,Conversions\n"
        "2024-01-01,Incomplete,Google Ads,100,5000,400,30\n"
    )
    data = {
        'dataset_file': (io.BytesIO(csv_content.encode('utf-8')), 'incomplete.csv')
    }
    response = auth_client.post('/datasets/', data=data, content_type='multipart/form-data', follow_redirects=True)
    assert b"Missing required columns in dataset" in response.data


def test_dataset_ownership_isolation(client, normal_user, second_user, sample_dataset):
    # Log in as second_user
    client.post('/auth/login', data={'login_id': second_user.username, 'password': 'Password123!'})

    # second_user attempts to select normal_user's dataset
    resp = client.post(f'/datasets/select/{sample_dataset.id}')
    assert resp.status_code == 404

    # second_user attempts to delete normal_user's dataset
    del_resp = client.post(f'/datasets/delete/{sample_dataset.id}')
    assert del_resp.status_code == 404


def test_load_sample_data_endpoint(auth_client, app, normal_user):
    resp = auth_client.post('/datasets/load-sample', follow_redirects=True)
    assert resp.status_code == 200
    assert b"Sample dataset loaded successfully" in resp.data

    with app.app_context():
        active = normal_user.get_active_dataset()
        assert active is not None
        assert active.row_count > 50

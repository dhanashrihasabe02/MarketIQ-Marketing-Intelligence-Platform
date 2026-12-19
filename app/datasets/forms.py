from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import SubmitField


class UploadDatasetForm(FlaskForm):
    dataset_file = FileField(
        'Upload Business Data (CSV or Excel)',
        validators=[
            FileRequired(message="Please select a CSV or Excel file to upload."),
            FileAllowed(['csv', 'xlsx', 'xls'], message="Only .csv, .xlsx, or .xls files are allowed.")
        ]
    )
    submit = SubmitField('Upload & Process Dataset')

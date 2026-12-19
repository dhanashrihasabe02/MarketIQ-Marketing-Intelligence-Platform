import os
import click
from app import create_app
from app.extensions import db
from app.models import User, ActivityLog
from app.utils.security import is_strong_password
from app.utils.data_processor import process_dataset_file

app = create_app(os.getenv('FLASK_ENV', 'development'))


@app.cli.command("init-db")
def init_db():
    """Initializes SQLite database tables."""
    with app.app_context():
        db.create_all()
        click.echo("[OK] Database tables created successfully.")


@app.cli.command("create-admin")
@click.option('--username', prompt=True, help="Admin username")
@click.option('--email', prompt=True, help="Admin email address")
@click.option('--full-name', prompt=True, default="Platform Administrator", help="Admin full name")
@click.option('--password', prompt=True, hide_input=True, confirmation_prompt=True, help="Admin password")
def create_admin(username, email, full_name, password):
    """Securely creates the initial Administrator account."""
    with app.app_context():
        db.create_all()

        username = username.strip().lower()
        email = email.strip().lower()

        # Check existing
        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            click.echo(f"[ERROR] A user with username '{username}' or email '{email}' already exists.")
            return

        is_strong, msg = is_strong_password(password)
        if not is_strong:
            click.echo(f"[ERROR] Password does not meet security requirements: {msg}")
            return

        admin = User(
            username=username,
            email=email,
            full_name=full_name.strip(),
            is_admin=True,
            is_active=True
        )
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()

        ActivityLog.log(
            action="ADMIN_CREATED_CLI",
            user_id=admin.id,
            details=f"Admin account created via CLI: {username} ({email})"
        )

        click.echo(f"[OK] Administrator account '{username}' successfully created!")


@app.cli.command("seed-sample")
@click.option('--username', default=None, help="Target username to load sample data for")
def seed_sample(username):
    """Loads realistic sample marketing data into a user account."""
    with app.app_context():
        db.create_all()
        if username:
            user = User.query.filter_by(username=username.strip().lower()).first()
        else:
            user = User.query.first()

        if not user:
            click.echo("[ERROR] No user found to seed data. Please register or create an admin first.")
            return

        sample_path = os.path.join(os.path.dirname(__file__), 'sample_data', 'sample_marketing_data.csv')
        if not os.path.exists(sample_path):
            sample_path = os.path.join(os.path.dirname(__file__), 'sample_data.csv')

        success, result, summary = process_dataset_file(sample_path, 'Sample Marketing Intelligence Dataset.csv', user)
        if success:
            click.echo(f"[OK] Sample data successfully seeded for user '{user.username}' ({summary['final_rows']} records).")
        else:
            click.echo(f"[ERROR] Failed to seed sample data: {result}")


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        # CLI command invoked (e.g. python run.py init-db, python run.py create-admin)
        app.cli.main(args=sys.argv[1:])
    else:
        # Development server started (e.g. python run.py)
        with app.app_context():
            db.create_all()
        port = int(os.getenv('PORT', 5000))
        app.run(host='127.0.0.1', port=port, debug=app.config.get('DEBUG', True))

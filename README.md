# Leave Adjustment System (Flask)

Quick start:
1. python -m venv venv
2. source venv/bin/activate  # on Windows use venv\Scripts\activate
3. pip install -r requirements.txt
4. export FLASK_APP=app.py
5. flask db init
6. flask db migrate -m "init"
7. flask db upgrade
8. flask run




flask shell

from app import create_app
from extensions import db
from models import User, Role
app = create_app()
app.app_context().push()  # Make sure the app context is active

old_hr = User.query.filter_by(email='oldhr@example.com').first()
if old_hr:
    db.session.delete(old_hr)
    db.session.commit()
    print("Old HR deleted.")
else:
    print("HR not found.")
------------------------------------
>>> from app import create_app
>>> from extensions import db
>>> from models import User, Role
>>> app = create_app()
>>> app.app_context().push()
>>> hr = User(name='HR Admin', email='hr@example.com', role=Role.HR)
>>> hr.set_password('securepassword')
>>> db.session.add(hr)
>>> db.session.commit()

# Initialize the DB
flask db init
flask db migrate -m "Initial migration"
flask db upgrade


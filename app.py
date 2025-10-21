from flask import Flask, render_template, redirect, url_for, flash, request
from config import Config
from extensions import db, login_manager, migrate, mail
from models import User, LeaveAllocation, LeaveApplication, Role
from forms import RegisterForm, LoginForm, LeaveApplyForm, AllocationForm, ReviewLeaveForm
from flask_login import login_user, logout_user, login_required, current_user
from flask_mail import Message
from datetime import datetime
from flask import Flask, request, abort




def create_app(config_class=Config):
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)

    login_manager.login_view = 'auth_login'

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/register', methods=['GET','POST'])
    def register():
        form = RegisterForm()
        if form.validate_on_submit():
            if User.query.filter_by(email=form.email.data.lower()).first():
                flash('Email already registered', 'warning')
                return redirect(url_for('register'))
            user = User(email=form.email.data.lower(), name=form.name.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            alloc = LeaveAllocation(user_id=user.id, casual_total=0, sick_total=0)
            db.session.add(alloc)
            db.session.commit()
            flash('Registration successful. Please login.', 'success')
            return redirect(url_for('auth_login'))
        return render_template('auth/register.html', form=form)

    @app.route('/login', methods=['GET','POST'])
    def auth_login():
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data.lower()).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                flash('Logged in', 'success')
                return redirect(url_for('dashboard'))
            flash('Invalid credentials', 'danger')
        return render_template('auth/login.html', form=form)

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('Logged out', 'info')
        return redirect(url_for('index'))

    @app.route('/dashboard')
    @login_required
    def dashboard():
        if current_user.role == Role.HR:
            users = User.query.order_by(User.created_at.desc()).all()
            allocations = LeaveAllocation.query.all()
            pending_apps = LeaveApplication.query.filter_by(status='pending').order_by(LeaveApplication.created_at.asc()).all()
            return render_template('hr/dashboard.html', users=users, allocations=allocations, pending_apps=pending_apps)
        else:
            allocation = LeaveAllocation.query.filter_by(user_id=current_user.id).first()
            applications = LeaveApplication.query.filter_by(user_id=current_user.id).order_by(LeaveApplication.created_at.desc()).all()
            return render_template('employee/dashboard.html', allocation=allocation, applications=applications)

    @app.route('/leave/apply', methods=['GET','POST'])
    @login_required
    def leave_apply():
        form = LeaveApplyForm()
        if form.validate_on_submit():
            alloc = LeaveAllocation.query.filter_by(user_id=current_user.id).first()
            if not alloc:
                flash('No allocation found. Contact HR.', 'warning')
                return redirect(url_for('dashboard'))
            if form.leave_type.data == 'casual' and form.days.data > alloc.remaining_casual():
                flash('Not enough casual leaves remaining for requested days.', 'danger')
                return redirect(url_for('leave_apply'))
            if form.leave_type.data == 'sick' and form.days.data > alloc.remaining_sick():
                flash('Not enough sick leaves remaining for requested days.', 'danger')
                return redirect(url_for('leave_apply'))

            # Create leave application
            app_entry = LeaveApplication(
                user_id=current_user.id,
                leave_type=form.leave_type.data,
                start_date=form.start_date.data,
                end_date=form.end_date.data,
                days=form.days.data,
                reason=form.reason.data
            )
            db.session.add(app_entry)
            db.session.commit()

            # --- Send email to HR ---
            try:
                hr_users = User.query.filter_by(role=Role.HR).all()
                hr_emails = [hr.email for hr in hr_users]
                msg = Message(
                    subject=f"New Leave Application from {current_user.name}",
                    recipients=hr_emails,
                    body=f"""
Hello HR,

{current_user.name} has applied for leave.

Type: {form.leave_type.data.capitalize()}
Days: {form.days.data}
From: {form.start_date.data} To: {form.end_date.data}
Reason: {form.reason.data}

Please review the application.
"""
                )
                mail.send(msg)
            except Exception as e:
                print(f"Error sending email to HR: {e}")

            flash('Leave application submitted. HR has been notified.', 'success')
            return redirect(url_for('dashboard'))
        return render_template('leave/apply.html', form=form)

    @app.route('/hr/allocate', methods=['GET','POST'])
    @login_required
    def hr_allocate():
        if current_user.role != Role.HR:
            flash('Unauthorized', 'danger')
            return redirect(url_for('dashboard'))
        form = AllocationForm()
        if form.validate_on_submit():
            alloc = LeaveAllocation.query.filter_by(user_id=form.user_id.data).first()
            if not alloc:
                alloc = LeaveAllocation(
                    user_id=form.user_id.data,
                    casual_total=form.casual_total.data,
                    sick_total=form.sick_total.data
                )
                db.session.add(alloc)
            else:
                alloc.casual_total = form.casual_total.data
                alloc.sick_total = form.sick_total.data
            db.session.commit()
            flash('Allocation updated', 'success')
            return redirect(url_for('dashboard'))
        return render_template('hr/allocate.html', alloc_form=form)

    @app.route('/hr/delete_user/<int:user_id>', methods=['POST'])
    @login_required
    def hr_delete_user(user_id):
        if current_user.role != Role.HR:
            flash('Unauthorized', 'danger')
            return redirect(url_for('dashboard'))

        user = User.query.get_or_404(user_id)

        if user.role == Role.HR:
            flash('Cannot delete another HR', 'warning')
            return redirect(url_for('dashboard'))

        # Delete leave allocations and applications
        LeaveAllocation.query.filter_by(user_id=user.id).delete()
        LeaveApplication.query.filter_by(user_id=user.id).delete()

        # Delete the user
        db.session.delete(user)
        db.session.commit()

        flash(f'User {user.name} deleted successfully.', 'success')
        return redirect(url_for('dashboard'))

    @app.route('/hr/review/<int:app_id>', methods=['GET','POST'])
    @login_required
    def hr_review(app_id):
        if current_user.role != Role.HR:
            flash('Unauthorized', 'danger')
            return redirect(url_for('dashboard'))
        application = LeaveApplication.query.get_or_404(app_id)
        form = ReviewLeaveForm()
        if form.validate_on_submit():
            application.status = form.status.data
            application.reviewed_by = current_user.id
            application.reviewed_at = datetime.utcnow()
            if application.status == 'approved':
                alloc = LeaveAllocation.query.filter_by(user_id=application.user_id).first()
                if application.leave_type == 'casual':
                    alloc.casual_used += application.days
                else:
                    alloc.sick_used += application.days

            db.session.commit()

            # --- Send email to employee ---
            try:
                msg = Message(
                    subject=f"Your Leave Application has been {application.status.capitalize()}",
                    recipients=[application.user.email],
                    body=f"""
Hello {application.user.name},

Your leave application from {application.start_date} to {application.end_date} 
({application.days} days of {application.leave_type}) has been {application.status}.

Reason: {application.reason}

Thank you,
HR Team
"""
                )
                mail.send(msg)
            except Exception as e:
                print(f"Error sending email to user: {e}")

            flash('Application updated and user notified.', 'success')
            return redirect(url_for('dashboard'))
        return render_template('hr/review.html', application=application, form=form)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', debug=True)

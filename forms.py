from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, SelectField, DateField, IntegerField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange

class RegisterForm(FlaskForm):
    name = StringField('Full name', validators=[DataRequired(), Length(2,120)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(6,128)])
    confirm = PasswordField('Confirm', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class LeaveApplyForm(FlaskForm):
    leave_type = SelectField('Leave type', choices=[('casual','Casual'),('sick','Sick')], validators=[DataRequired()])
    start_date = DateField('Start date', validators=[DataRequired()])
    end_date = DateField('End date', validators=[DataRequired()])
    days = IntegerField('Number of days', validators=[DataRequired(), NumberRange(min=1)])
    reason = TextAreaField('Reason', validators=[DataRequired(), Length(max=2000)])
    submit = SubmitField('Apply')

class AllocationForm(FlaskForm):
    user_id = IntegerField('User ID', validators=[DataRequired(), NumberRange(min=1)])
    casual_total = IntegerField('Casual total', validators=[DataRequired(), NumberRange(min=0)])
    sick_total = IntegerField('Sick total', validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField('Allocate')

class ReviewLeaveForm(FlaskForm):
    status = SelectField('Action', choices=[('approved','Approve'),('rejected','Reject')], validators=[DataRequired()])
    submit = SubmitField('Submit')

"""
StudentSmart 2.0 - Hire Platform
Complete Flask Application - UPDATED VERSION
Author: StudentSmart Team
"""

from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import json
import os

# ==================== APP CONFIGURATION ====================

app = Flask(__name__)

# Secret key for sessions (CHANGE THIS IN PRODUCTION!)
app.config['SECRET_KEY'] = 'studentsmart-hire-2024-secret-key-change-this'

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hire_platform.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,
    'pool_recycle': 300,
}

# Session Configuration
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# Initialize Database
db = SQLAlchemy(app)


# ==================== DATABASE MODELS ====================

class HireUser(db.Model):
    """User model for Hire Platform"""
    __tablename__ = 'hire_users'
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    password = db.Column(db.String(500), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    profile = db.relationship('StudentProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    applications = db.relationship('Application', backref='user', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<HireUser {self.email}>'


class StudentProfile(db.Model):
    """Complete student profile with all professional information"""
    __tablename__ = 'student_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('hire_users.id', ondelete='CASCADE'), nullable=False)
    
    # Personal Information
    phone = db.Column(db.String(20))
    location = db.Column(db.String(200))
    linkedin = db.Column(db.String(500))
    github = db.Column(db.String(500))
    portfolio = db.Column(db.String(500))
    profile_image = db.Column(db.Text)
    
    # Education
    college = db.Column(db.String(300))
    degree = db.Column(db.String(100))
    major = db.Column(db.String(200))
    graduation_year = db.Column(db.Integer)
    cgpa = db.Column(db.Float)
    
    # Role Preferences
    role1 = db.Column(db.String(200))
    role2 = db.Column(db.String(200))
    role3 = db.Column(db.String(200))
    availability = db.Column(db.String(100))
    expected_stipend = db.Column(db.String(100))
    
    # Skills and Bio
    skills = db.Column(db.Text)  # JSON string
    bio = db.Column(db.Text)
    experience = db.Column(db.Text)  # JSON string
    projects = db.Column(db.Text)  # JSON string
    certifications = db.Column(db.Text)  # JSON string
    
    # Status
    verified = db.Column(db.Boolean, default=False)
    profile_complete = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert profile to dictionary for JSON responses"""
        return {
            'id': self.id,
            'fullName': self.user.full_name,
            'email': self.user.email,
            'phone': self.phone,
            'location': self.location,
            'linkedin': self.linkedin,
            'github': self.github,
            'portfolio': self.portfolio,
            'profileImage': self.profile_image,
            'college': self.college,
            'degree': self.degree,
            'major': self.major,
            'graduationYear': self.graduation_year,
            'cgpa': self.cgpa,
            'role1': self.role1,
            'role2': self.role2,
            'role3': self.role3,
            'availability': self.availability,
            'expectedStipend': self.expected_stipend,
            'skills': json.loads(self.skills) if self.skills else [],
            'bio': self.bio,
            'experience': json.loads(self.experience) if self.experience else [],
            'projects': json.loads(self.projects) if self.projects else [],
            'certifications': json.loads(self.certifications) if self.certifications else [],
            'verified': self.verified
        }


class Internship(db.Model):
    """Internship opportunities"""
    __tablename__ = 'internships'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    company = db.Column(db.String(300), nullable=False)
    location = db.Column(db.String(200))
    type = db.Column(db.String(100))
    duration = db.Column(db.String(100))
    stipend = db.Column(db.String(200))
    skills = db.Column(db.Text)  # JSON string
    description = db.Column(db.Text)
    requirements = db.Column(db.Text)
    link = db.Column(db.String(500))
    category = db.Column(db.String(100))
    posted_date = db.Column(db.DateTime, default=datetime.utcnow)
    active = db.Column(db.Boolean, default=True)
    
    # Relationship
    applications = db.relationship('Application', backref='internship', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert internship to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'company': self.company,
            'location': self.location,
            'type': self.type,
            'duration': self.duration,
            'stipend': self.stipend,
            'skills': json.loads(self.skills) if self.skills else [],
            'description': self.description,
            'requirements': self.requirements,
            'link': self.link,
            'category': self.category,
            'posted': get_time_ago(self.posted_date),
            'applications': len(self.applications)
        }


class Application(db.Model):
    """Student applications to internships"""
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('hire_users.id', ondelete='CASCADE'), nullable=False)
    internship_id = db.Column(db.Integer, db.ForeignKey('internships.id', ondelete='CASCADE'), nullable=False)
    status = db.Column(db.String(50), default='pending')  # pending, accepted, rejected
    applied_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert application to dictionary"""
        return {
            'id': self.id,
            'internship': self.internship.to_dict() if self.internship else None,
            'status': self.status,
            'appliedDate': self.applied_date.strftime('%Y-%m-%d'),
            'appliedAgo': get_time_ago(self.applied_date)
        }


# ==================== HELPER FUNCTIONS ====================

def get_time_ago(date):
    """Calculate time ago string from datetime"""
    now = datetime.utcnow()
    diff = now - date
    
    if diff.days > 30:
        months = diff.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    elif diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    else:
        return "Just now"


def require_auth(f):
    """Decorator to require authentication"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'hire_user_id' not in session:
            return jsonify({'success': False, 'message': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function


def require_admin(f):
    """Decorator to require admin authentication"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'hire_user_id' not in session or not session.get('hire_is_admin'):
            return jsonify({'success': False, 'message': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function


# ==================== PUBLIC ROUTES ====================

@app.route('/')
@app.route('/hire')
def hire_landing():
    """Landing page - Toptal inspired design"""
    return render_template('hire.html')


@app.route('/hire/login')
def hire_login():
    """Login/Register page"""
    return render_template('hire-login.html')


# ==================== AUTHENTICATION ROUTES ====================

@app.route('/hire/api/register', methods=['POST'])
def hire_register():
    """Register new user"""
    try:
        data = request.json
        name = data.get('name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        # Validation
        if not name or not email or not password:
            return jsonify({'success': False, 'message': 'All fields are required'}), 400
        
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters'}), 400
        
        # Check if user exists
        existing_user = HireUser.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({'success': False, 'message': 'Email already registered'}), 400
        
        # Create new user
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = HireUser(
            full_name=name,
            email=email,
            password=hashed_password
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # Set session
        session.permanent = True
        session['hire_user_id'] = new_user.id
        session['hire_user_name'] = new_user.full_name
        session['hire_is_admin'] = new_user.is_admin
        
        return jsonify({
            'success': True, 
            'message': 'Registration successful',
            'user': {
                'id': new_user.id,
                'name': new_user.full_name,
                'email': new_user.email
            }
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Registration error: {str(e)}")
        return jsonify({'success': False, 'message': 'Registration failed. Please try again.'}), 500


@app.route('/hire/api/login', methods=['POST'])
def hire_login_api():
    """Login user - ENHANCED VERSION WITH DEBUG"""
    try:
        data = request.json
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        print("\n" + "="*60)
        print("LOGIN ATTEMPT")
        print("="*60)
        print(f"Email: {email}")
        print(f"Password Length: {len(password)}")
        
        # Validation
        if not email or not password:
            print("Error: Missing email or password")
            return jsonify({'success': False, 'message': 'Email and password are required'}), 400
        
        # Find user
        user = HireUser.query.filter_by(email=email).first()
        
        if not user:
            print(f"Error: User not found with email: {email}")
            print("="*60 + "\n")
            return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
        
        print(f"User Found: {user.full_name} (ID: {user.id})")
        print(f"Is Admin: {user.is_admin}")
        print(f"Password Hash: {user.password[:50]}...")
        
        # Check password
        password_valid = check_password_hash(user.password, password)
        print(f"Password Valid: {password_valid}")
        
        if not password_valid:
            print("Error: Invalid password")
            print("="*60 + "\n")
            return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
        
        # Set session
        session.permanent = True
        session['hire_user_id'] = user.id
        session['hire_user_name'] = user.full_name
        session['hire_is_admin'] = user.is_admin
        
        print("SUCCESS: Login successful!")
        print(f"Session Set - User ID: {session['hire_user_id']}")
        print("="*60 + "\n")
        
        return jsonify({
            'success': True, 
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'name': user.full_name,
                'email': user.email,
                'is_admin': user.is_admin
            }
        })
        
    except Exception as e:
        print(f"Login Exception: {str(e)}")
        import traceback
        traceback.print_exc()
        print("="*60 + "\n")
        return jsonify({'success': False, 'message': 'Login failed. Please try again.'}), 500


@app.route('/hire/logout')
def hire_logout():
    """Logout user"""
    session.pop('hire_user_id', None)
    session.pop('hire_user_name', None)
    session.pop('hire_is_admin', None)
    return redirect('/hire/login')


# ==================== STUDENT PROFILE ROUTES ====================

@app.route('/hire/profile-form')
def hire_profile_form():
    """Profile completion form page"""
    if 'hire_user_id' not in session:
        return redirect('/hire/login')
    return render_template('profile-form.html')


@app.route('/hire/api/submit-profile', methods=['POST'])
@require_auth
def submit_profile():
    """Submit or update student profile"""
    try:
        data = request.json
        user_id = session['hire_user_id']
        
        # Validation
        required_fields = ['personalInfo', 'education', 'preferences', 'skills', 'bio']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'message': f'Missing required field: {field}'}), 400
        
        # Check if profile exists
        profile = StudentProfile.query.filter_by(user_id=user_id).first()
        
        if profile:
            # Update existing profile
            profile.phone = data['personalInfo'].get('phone')
            profile.location = data['personalInfo'].get('location')
            profile.linkedin = data['personalInfo'].get('linkedin')
            profile.github = data['personalInfo'].get('github')
            profile.portfolio = data['personalInfo'].get('portfolio')
            profile.profile_image = data['personalInfo'].get('profileImage')
            
            profile.college = data['education'].get('college')
            profile.degree = data['education'].get('degree')
            profile.major = data['education'].get('major')
            profile.graduation_year = int(data['education'].get('graduationYear', 0))
            profile.cgpa = float(data['education'].get('cgpa', 0))
            
            profile.role1 = data['preferences'].get('role1')
            profile.role2 = data['preferences'].get('role2')
            profile.role3 = data['preferences'].get('role3')
            profile.availability = data['preferences'].get('availability')
            profile.expected_stipend = data['preferences'].get('expectedStipend')
            
            profile.skills = json.dumps(data.get('skills', []))
            profile.bio = data.get('bio')
            profile.experience = json.dumps(data.get('experience', []))
            profile.projects = json.dumps(data.get('projects', []))
            profile.certifications = json.dumps(data.get('certifications', []))
            profile.profile_complete = True
            profile.updated_at = datetime.utcnow()
            
        else:
            # Create new profile
            profile = StudentProfile(
                user_id=user_id,
                phone=data['personalInfo'].get('phone'),
                location=data['personalInfo'].get('location'),
                linkedin=data['personalInfo'].get('linkedin'),
                github=data['personalInfo'].get('github'),
                portfolio=data['personalInfo'].get('portfolio'),
                profile_image=data['personalInfo'].get('profileImage'),
                
                college=data['education'].get('college'),
                degree=data['education'].get('degree'),
                major=data['education'].get('major'),
                graduation_year=int(data['education'].get('graduationYear', 0)),
                cgpa=float(data['education'].get('cgpa', 0)),
                
                role1=data['preferences'].get('role1'),
                role2=data['preferences'].get('role2'),
                role3=data['preferences'].get('role3'),
                availability=data['preferences'].get('availability'),
                expected_stipend=data['preferences'].get('expectedStipend'),
                
                skills=json.dumps(data.get('skills', [])),
                bio=data.get('bio'),
                experience=json.dumps(data.get('experience', [])),
                projects=json.dumps(data.get('projects', [])),
                certifications=json.dumps(data.get('certifications', [])),
                profile_complete=True
            )
            db.session.add(profile)
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Profile saved successfully'})
        
    except Exception as e:
        db.session.rollback()
        print(f"Profile submission error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to save profile. Please try again.'}), 500


@app.route('/hire/student-profile')
def student_profile_view():
    """Student profile display page (Toptal style)"""
    return render_template('student-profile.html')


@app.route('/hire/api/student/<int:student_id>')
def get_student_profile(student_id):
    """Get student profile by ID"""
    try:
        user = HireUser.query.get(student_id)
        if not user or not user.profile:
            return jsonify({'success': False, 'message': 'Student not found'}), 404
        
        profile_data = user.profile.to_dict()
        return jsonify(profile_data)
        
    except Exception as e:
        print(f"Get profile error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to load profile'}), 500


@app.route('/hire/api/my-profile')
@require_auth
def get_my_profile():
    """Get logged-in user's profile"""
    try:
        user_id = session['hire_user_id']
        user = HireUser.query.get(user_id)
        
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        if not user.profile:
            # Return basic user info even if profile not complete
            return jsonify({
                'id': user.id,
                'fullName': user.full_name,
                'email': user.email
            })
        
        profile_data = user.profile.to_dict()
        return jsonify(profile_data)
        
    except Exception as e:
        print(f"Get my profile error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to load profile'}), 500


@app.route('/hire/profile')
def student_profile():
    """Redirect to logged-in student's profile"""
    if 'hire_user_id' not in session:
        return redirect('/hire/login')
    return redirect(f'/hire/student-profile?id={session["hire_user_id"]}')


@app.route('/hire/settings')
def settings():
    """Settings page - redirects to profile form for editing"""
    if 'hire_user_id' not in session:
        return redirect('/hire/login')
    return redirect('/hire/profile-form')


# ==================== INTERNSHIP ROUTES ====================

@app.route('/hire/internship-portal')
def internship_portal():
    """Internship listings page"""
    if 'hire_user_id' not in session:
        return redirect('/hire/login')
    return render_template('internship-portal.html')


@app.route('/hire/api/internships')
def get_internships():
    """Get all active internships"""
    try:
        internships = Internship.query.filter_by(active=True).order_by(Internship.posted_date.desc()).all()
        
        internships_list = [internship.to_dict() for internship in internships]
        
        return jsonify({'success': True, 'internships': internships_list})
        
    except Exception as e:
        print(f"Get internships error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to load internships'}), 500


@app.route('/hire/my-applications')
def my_applications():
    """Student's applications page"""
    if 'hire_user_id' not in session:
        return redirect('/hire/login')
    return render_template('my-applications.html')


@app.route('/hire/api/my-applications')
@require_auth
def get_my_applications():
    """Get logged-in user's applications"""
    try:
        user_id = session['hire_user_id']
        applications = Application.query.filter_by(user_id=user_id).order_by(Application.applied_date.desc()).all()
        
        applications_list = [app.to_dict() for app in applications]
        
        return jsonify({'success': True, 'applications': applications_list})
        
    except Exception as e:
        print(f"Get applications error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to load applications'}), 500


@app.route('/hire/api/apply/<int:internship_id>', methods=['POST'])
@require_auth
def apply_to_internship(internship_id):
    """Apply to an internship"""
    try:
        user_id = session['hire_user_id']
        
        # Check if already applied
        existing = Application.query.filter_by(user_id=user_id, internship_id=internship_id).first()
        if existing:
            return jsonify({'success': False, 'message': 'You have already applied to this internship'}), 400
        
        # Check if internship exists
        internship = Internship.query.get(internship_id)
        if not internship:
            return jsonify({'success': False, 'message': 'Internship not found'}), 404
        
        # Create application
        application = Application(user_id=user_id, internship_id=internship_id)
        db.session.add(application)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Application submitted successfully'})
        
    except Exception as e:
        db.session.rollback()
        print(f"Apply error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to submit application'}), 500


# ==================== ADMIN ROUTES ====================

@app.route('/hire/admin/dashboard')
def admin_dashboard():
    """Admin dashboard page"""
    if 'hire_user_id' not in session or not session.get('hire_is_admin'):
        return redirect('/hire/login')
    return render_template('admin-dashboard.html')


@app.route('/hire/api/admin/students')
@require_admin
def admin_get_students():
    """Get all students (admin only)"""
    try:
        users = HireUser.query.filter_by(is_admin=False).all()
        
        students_list = []
        for user in users:
            if user.profile:
                student_data = {
                    'id': user.id,
                    'fullName': user.full_name,
                    'email': user.email,
                    'phone': user.profile.phone,
                    'location': user.profile.location,
                    'college': user.profile.college,
                    'degree': user.profile.degree,
                    'major': user.profile.major,
                    'cgpa': user.profile.cgpa,
                    'role1': user.profile.role1,
                    'role2': user.profile.role2,
                    'role3': user.profile.role3,
                    'availability': user.profile.availability,
                    'skills': json.loads(user.profile.skills) if user.profile.skills else [],
                    'verified': user.profile.verified,
                    'profileImage': user.profile.profile_image
                }
                students_list.append(student_data)
        
        return jsonify({'success': True, 'students': students_list})
        
    except Exception as e:
        print(f"Get students error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to load students'}), 500


@app.route('/hire/api/admin/student/<int:student_id>', methods=['DELETE'])
@require_admin
def admin_delete_student(student_id):
    """Delete student (admin only)"""
    try:
        user = HireUser.query.get(student_id)
        if not user:
            return jsonify({'success': False, 'message': 'Student not found'}), 404
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Student deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        print(f"Delete student error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to delete student'}), 500


@app.route('/hire/admin/add-internship')
def admin_add_internship_page():
    """Add internship page (admin only)"""
    if 'hire_user_id' not in session or not session.get('hire_is_admin'):
        return redirect('/hire/login')
    return render_template('add-internship.html')


@app.route('/hire/api/admin/internship', methods=['POST'])
@require_admin
def admin_add_internship():
    """Add new internship (admin only)"""
    try:
        data = request.json
        
        # Validation
        required_fields = ['title', 'company', 'location', 'type', 'duration', 'stipend', 'category', 'skills', 'link']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'success': False, 'message': f'Missing required field: {field}'}), 400
        
        internship = Internship(
            title=data['title'],
            company=data['company'],
            location=data['location'],
            type=data['type'],
            duration=data['duration'],
            stipend=data['stipend'],
            skills=json.dumps(data['skills']),
            description=data.get('description', ''),
            requirements=data.get('requirements', ''),
            link=data['link'],
            category=data['category']
        )
        
        db.session.add(internship)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Internship added successfully'})
        
    except Exception as e:
        db.session.rollback()
        print(f"Add internship error: {str(e)}")
        return jsonify({'success': False, 'message': 'Failed to add internship'}), 500


# ==================== SETUP & DEBUG ROUTES ====================

@app.route('/hire/setup')
def setup_database():
    """Complete database setup - ONE-CLICK SOLUTION"""
    try:
        # Create all tables
        db.create_all()
        
        # Check if admin exists
        admin = HireUser.query.filter_by(email='admin@studentsmart.com').first()
        
        if not admin:
            # Create admin account
            hashed_password = generate_password_hash('admin123', method='pbkdf2:sha256')
            admin = HireUser(
                full_name='Admin',
                email='admin@studentsmart.com',
                password=hashed_password,
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            
            admin_created = True
        else:
            admin_created = False
        
        # Verify admin
        admin = HireUser.query.filter_by(email='admin@studentsmart.com').first()
        password_valid = check_password_hash(admin.password, 'admin123')
        
        # Get table info
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        
        # Count users
        user_count = HireUser.query.count()
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Setup Complete</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    max-width: 800px;
                    margin: 50px auto;
                    padding: 30px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                }}
                .container {{
                    background: white;
                    border-radius: 20px;
                    padding: 40px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                }}
                h1 {{
                    color: #6C5CE7;
                    margin-bottom: 30px;
                    display: flex;
                    align-items: center;
                    gap: 15px;
                }}
                .success {{ background: #d4edda; border-left: 4px solid #28a745; padding: 15px; margin: 15px 0; border-radius: 5px; }}
                .info {{ background: #d1ecf1; border-left: 4px solid #0c5460; padding: 15px; margin: 15px 0; border-radius: 5px; }}
                .warning {{ background: #fff3cd; border-left: 4px solid #856404; padding: 15px; margin: 15px 0; border-radius: 5px; }}
                .error {{ background: #f8d7da; border-left: 4px solid #721c24; padding: 15px; margin: 15px 0; border-radius: 5px; }}
                .btn {{
                    display: inline-block;
                    padding: 12px 30px;
                    margin: 10px 10px 10px 0;
                    background: linear-gradient(135deg, #6C5CE7, #FD79A8);
                    color: white;
                    text-decoration: none;
                    border-radius: 25px;
                    font-weight: 600;
                    transition: transform 0.2s;
                }}
                .btn:hover {{ transform: translateY(-2px); }}
                .btn-secondary {{
                    background: white;
                    color: #6C5CE7;
                    border: 2px solid #6C5CE7;
                }}
                ul {{ list-style: none; padding: 0; }}
                li {{ padding: 8px 0; }}
                li:before {{ content: "✓ "; color: #28a745; font-weight: bold; margin-right: 8px; }}
                .status {{ font-size: 48px; }}
                .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 20px 0; }}
                .card {{ background: #f8f9fa; padding: 20px; border-radius: 10px; }}
                .card h3 {{ margin-top: 0; color: #6C5CE7; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1><span class="status">✅</span> Setup Complete!</h1>
                
                <div class="{'success' if admin_created else 'info'}">
                    <h3>{'Admin Account Created' if admin_created else 'Admin Account Already Exists'}</h3>
                    <p><strong>Email:</strong> admin@studentsmart.com</p>
                    <p><strong>Password:</strong> admin123</p>
                    <p><strong>Status:</strong> {'✅ Password Valid' if password_valid else '❌ Password Invalid'}</p>
                </div>
                
                <div class="grid">
                    <div class="card">
                        <h3>📊 Database Info</h3>
                        <ul>
                            <li>Total Users: {user_count}</li>
                            <li>Tables: {len(tables)}</li>
                            <li>Admin Verified: {'Yes' if password_valid else 'No'}</li>
                        </ul>
                    </div>
                    
                    <div class="card">
                        <h3>📋 Tables Created</h3>
                        <ul>
                            {''.join([f'<li>{table}</li>' for table in tables])}
                        </ul>
                    </div>
                </div>
                
                <div class="info">
                    <h3>🚀 Next Steps</h3>
                    <ol style="list-style: decimal; padding-left: 20px;">
                        <li style="padding: 5px 0;">Click "Go to Login" below</li>
                        <li style="padding: 5px 0;">Use the admin credentials to login</li>
                        <li style="padding: 5px 0;">Start managing your platform!</li>
                    </ol>
                </div>
                
                <div style="margin-top: 30px;">
                    <a href="/hire/login" class="btn">Go to Login</a>
                    <a href="/hire/debug-admin" class="btn btn-secondary">Debug Admin</a>
                    <a href="/hire" class="btn btn-secondary">Home</a>
                </div>
            </div>
        </body>
        </html>
        '''
        
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Setup Error</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    max-width: 800px;
                    margin: 50px auto;
                    padding: 30px;
                    background: #f8d7da;
                }}
                .error {{
                    background: white;
                    padding: 30px;
                    border-radius: 10px;
                    border-left: 5px solid #dc3545;
                }}
                pre {{
                    background: #f8f9fa;
                    padding: 20px;
                    border-radius: 5px;
                    overflow-x: auto;
                }}
            </style>
        </head>
        <body>
            <div class="error">
                <h2>❌ Setup Error</h2>
                <p><strong>Error:</strong> {str(e)}</p>
                <h3>Stack Trace:</h3>
                <pre>{error_trace}</pre>
                <p><a href="/hire/setup">Try Again</a></p>
            </div>
        </body>
        </html>
        '''


@app.route('/hire/debug-admin')
def debug_admin():
    """Debug admin account - DETAILED INFO"""
    try:
        admin = HireUser.query.filter_by(email='admin@studentsmart.com').first()
        
        if not admin:
            return '''
            <!DOCTYPE html>
            <html>
            <head>
                <title>Admin Not Found</title>
                <style>
                    body { font-family: Arial; max-width: 600px; margin: 50px auto; padding: 20px; }
                    .error { background: #f8d7da; padding: 20px; border-radius: 10px; border-left: 5px solid #dc3545; }
                    .btn { display: inline-block; padding: 10px 20px; background: #6C5CE7; color: white; text-decoration: none; border-radius: 5px; margin-top: 15px; }
                </style>
            </head>
            <body>
                <div class="error">
                    <h2>❌ Admin Account Not Found</h2>
                    <p>No admin account exists in the database.</p>
                    <a href="/hire/setup" class="btn">Run Setup</a>
                </div>
            </body>
            </html>
            '''
        
        # Test password
        test_password = 'admin123'
        password_valid = check_password_hash(admin.password, test_password)
        
        # Get all users for context
        all_users = HireUser.query.all()
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Admin Debug Info</title>
            <style>
                body {{
                    font-family: 'Courier New', monospace;
                    padding: 20px;
                    max-width: 900px;
                    margin: 0 auto;
                    background: #1e1e1e;
                    color: #d4d4d4;
                }}
                .section {{
                    background: #252526;
                    padding: 20px;
                    margin: 20px 0;
                    border-radius: 8px;
                    border-left: 4px solid #6C5CE7;
                }}
                .success {{ color: #4ec9b0; }}
                .error {{ color: #f48771; }}
                .key {{ color: #9cdcfe; }}
                .value {{ color: #ce9178; }}
                h2 {{ color: #6C5CE7; margin-top: 0; }}
                .btn {{
                    display: inline-block;
                    padding: 10px 20px;
                    background: #6C5CE7;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin: 5px;
                }}
                table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
                th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #3e3e42; }}
                th {{ background: #2d2d30; }}
            </style>
        </head>
        <body>
            <h1>🔍 Admin Account Debug Info</h1>
            
            <div class="section">
                <h2>Admin Account Details</h2>
                <table>
                    <tr>
                        <th>Property</th>
                        <th>Value</th>
                    </tr>
                    <tr>
                        <td class="key">ID</td>
                        <td class="value">{admin.id}</td>
                    </tr>
                    <tr>
                        <td class="key">Email</td>
                        <td class="value">{admin.email}</td>
                    </tr>
                    <tr>
                        <td class="key">Full Name</td>
                        <td class="value">{admin.full_name}</td>
                    </tr>
                    <tr>
                        <td class="key">Is Admin</td>
                        <td class="value">{admin.is_admin}</td>
                    </tr>
                    <tr>
                        <td class="key">Created At</td>
                        <td class="value">{admin.created_at}</td>
                    </tr>
                    <tr>
                        <td class="key">Password Hash</td>
                        <td class="value" style="word-break: break-all; font-size: 0.85em;">{admin.password[:80]}...</td>
                    </tr>
                </table>
            </div>
            
            <div class="section">
                <h2>Password Verification Test</h2>
                <p><span class="key">Test Password:</span> <span class="value">admin123</span></p>
                <p><span class="key">Result:</span> <span class="{'success' if password_valid else 'error'}">
                    {'✅ VALID - Password is correct!' if password_valid else '❌ INVALID - Password does not match!'}
                </span></p>
            </div>
            
            <div class="section">
                <h2>Database Statistics</h2>
                <p><span class="key">Total Users:</span> <span class="value">{len(all_users)}</span></p>
                <p><span class="key">Admin Users:</span> <span class="value">{sum(1 for u in all_users if u.is_admin)}</span></p>
                <p><span class="key">Regular Users:</span> <span class="value">{sum(1 for u in all_users if not u.is_admin)}</span></p>
            </div>
            
            <div class="section">
                <h2>All Users</h2>
                <table>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Email</th>
                        <th>Admin</th>
                    </tr>
                    {''.join([f'''
                    <tr>
                        <td>{u.id}</td>
                        <td>{u.full_name}</td>
                        <td>{u.email}</td>
                        <td>{'✅' if u.is_admin else '❌'}</td>
                    </tr>
                    ''' for u in all_users])}
                </table>
            </div>
            
            <div style="margin-top: 30px;">
                <a href="/hire/login" class="btn">Go to Login</a>
                <a href="/hire/setup" class="btn">Re-run Setup</a>
            </div>
        </body>
        </html>
        '''
        
    except Exception as e:
        import traceback
        return f'''
        <!DOCTYPE html>
        <html>
        <head><title>Debug Error</title></head>
        <body style="font-family: monospace; padding: 20px; background: #1e1e1e; color: #d4d4d4;">
            <h2 style="color: #f48771;">❌ Debug Error</h2>
            <pre style="background: #252526; padding: 20px; border-radius: 5px; overflow-x: auto;">{traceback.format_exc()}</pre>
            <a href="/hire/setup" style="display: inline-block; padding: 10px 20px; background: #6C5CE7; color: white; text-decoration: none; border-radius: 5px; margin-top: 15px;">Run Setup</a>
        </body>
        </html>
        '''


@app.route('/hire/create-admin')
def create_admin():
    """Legacy admin creation route - redirects to setup"""
    return redirect('/hire/setup')


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(e):
    return jsonify({'success': False, 'message': 'Resource not found'}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({'success': False, 'message': 'Internal server error'}), 500


# ==================== RUN APPLICATION ====================

if __name__ == '__main__':
    # Create database tables on startup
    with app.app_context():
        db.create_all()
        
        # Check if setup is needed
        user_count = HireUser.query.count()
        admin_exists = HireUser.query.filter_by(email='admin@studentsmart.com').first()
        
        print("\n" + "="*70)
        print("  ✅ STUDENTSMART 2.0 - HIRE PLATFORM")
        print("="*70)
        print(f"\n📊 Database: hire_platform.db")
        print(f"🌐 Server: http://localhost:5001")
        print(f"👥 Total Users: {user_count}")
        print(f"🔐 Admin Status: {'✅ Configured' if admin_exists else '❌ Not Configured'}")
        print("\n" + "="*70)
        
        if not admin_exists:
            print("\n⚠️  SETUP REQUIRED!")
            print("="*70)
            print("🚀 Visit: http://localhost:5001/hire/setup")
            print("   This will create the admin account automatically")
        else:
            print("\n🎯 READY TO USE!")
            print("="*70)
            print("📍 Main Routes:")
            print("   • Login: http://localhost:5001/hire/login")
            print("   • Home: http://localhost:5001/hire")
            print("   • Debug: http://localhost:5001/hire/debug-admin")
        
        print("\n🔑 Admin Credentials:")
        print("   Email: admin@studentsmart.com")
        print("   Password: admin123")
        print("\n" + "="*70 + "\n")
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5001)
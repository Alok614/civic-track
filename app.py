from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'civictrack-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///civictrack.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    address = db.Column(db.String(200), nullable=True)
    pincode = db.Column(db.String(10), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Issue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='Reported')  # Reported, In Progress, Resolved
    address = db.Column(db.String(200), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # Anonymous reports allowed
    is_anonymous = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class IssuePhoto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    issue_id = db.Column(db.Integer, db.ForeignKey('issue.id'), nullable=False)
    filename = db.Column(db.String(200), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class IssueFlag(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    issue_id = db.Column(db.Integer, db.ForeignKey('issue.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    reason = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class StatusLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    issue_id = db.Column(db.Integer, db.ForeignKey('issue.id'), nullable=False)
    old_status = db.Column(db.String(20), nullable=False)
    new_status = db.Column(db.String(20), nullable=False)
    changed_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Helper Functions

def allowed_file(filename):
    """Check if uploaded file is allowed"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Routes
@app.route('/')
def index():
    """Home page with overview of recent issues"""
    recent_issues = Issue.query.order_by(Issue.created_at.desc()).limit(5).all()
    stats = {
        'total_issues': Issue.query.count(),
        'resolved_issues': Issue.query.filter_by(status='Resolved').count(),
        'pending_issues': Issue.query.filter_by(status='Reported').count()
    }
    return render_template('index.html', recent_issues=recent_issues, stats=stats)

@app.route('/report', methods=['GET', 'POST'])
def report_issue():
    """Report a new civic issue"""
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        category = request.form.get('category')
        address = request.form.get('address')
        pincode = request.form.get('pincode')
        is_anonymous = request.form.get('anonymous') == 'on'
        
        # Create new issue
        issue = Issue(
            title=title,
            description=description,
            category=category,
            address=address,
            pincode=pincode,
            user_id=current_user.id if current_user.is_authenticated else None,
            is_anonymous=is_anonymous
        )
        
        db.session.add(issue)
        db.session.flush()  # Get the issue ID
        
        # Handle photo uploads
        photos = request.files.getlist('photos')
        for photo in photos:
            if photo and allowed_file(photo.filename):
                filename = secure_filename(f"{issue.id}_{photo.filename}")
                photo.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                
                issue_photo = IssuePhoto(issue_id=issue.id, filename=filename)
                db.session.add(issue_photo)
        
        db.session.commit()
        flash('Issue reported successfully!', 'success')
        return redirect(url_for('view_issue', issue_id=issue.id))
    
    return render_template('report.html')

@app.route('/map')
def map_view():
    """Interactive map showing all issues"""
    issues = Issue.query.all()
    return render_template('map.html', issues=issues)

@app.route('/api/issues')
def api_issues():
    """API endpoint for getting issues with filters"""
    user_pincode = request.args.get('pincode')
    category = request.args.get('category')
    status = request.args.get('status')
    
    issues = Issue.query
    
    # Apply filters
    if category:
        issues = issues.filter_by(category=category)
    if status:
        issues = issues.filter_by(status=status)
    if user_pincode:
        issues = issues.filter_by(pincode=user_pincode)
    
    issues = issues.all()
    
    # Return all issues
    return jsonify([{
        'id': issue.id,
        'title': issue.title,
        'category': issue.category,
        'status': issue.status,
        'address': issue.address,
        'pincode': issue.pincode,
        'created_at': issue.created_at.isoformat()
    } for issue in issues])

@app.route('/issue/<int:issue_id>')
def view_issue(issue_id):
    """View detailed information about an issue"""
    issue = Issue.query.get_or_404(issue_id)
    photos = IssuePhoto.query.filter_by(issue_id=issue_id).all()
    status_logs = StatusLog.query.filter_by(issue_id=issue_id).order_by(StatusLog.created_at.desc()).all()
    flags = IssueFlag.query.filter_by(issue_id=issue_id).count()
    
    return render_template('issue_detail.html', issue=issue, photos=photos, status_logs=status_logs, flags=flags)

@app.route('/flag/<int:issue_id>', methods=['POST'])
@login_required
def flag_issue(issue_id):
    """Flag an issue as inappropriate"""
    reason = request.form.get('reason')
    
    # Check if user already flagged this issue
    existing_flag = IssueFlag.query.filter_by(issue_id=issue_id, user_id=current_user.id).first()
    if existing_flag:
        flash('You have already flagged this issue', 'error')
        return redirect(url_for('view_issue', issue_id=issue_id))
    
    flag = IssueFlag(issue_id=issue_id, user_id=current_user.id, reason=reason)
    db.session.add(flag)
    db.session.commit()
    
    # Check if issue should be auto-hidden (flagged by multiple users)
    flag_count = IssueFlag.query.filter_by(issue_id=issue_id).count()
    if flag_count >= 3:  # Auto-hide after 3 flags
        issue = Issue.query.get(issue_id)
        issue.status = 'Hidden'
        db.session.commit()
        flash('Issue has been hidden due to multiple flags', 'warning')
    
    flash('Issue flagged successfully', 'success')
    return redirect(url_for('view_issue', issue_id=issue_id))

@app.route('/admin')
@login_required
def admin_panel():
    """Admin panel for managing issues"""
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('index'))
    
    issues = Issue.query.order_by(Issue.created_at.desc()).all()
    flagged_issues = Issue.query.join(IssueFlag).group_by(Issue.id).having(db.func.count(IssueFlag.id) >= 1).all()
    
    # Analytics
    total_issues = Issue.query.count()
    category_stats = db.session.query(Issue.category, db.func.count(Issue.id)).group_by(Issue.category).all()
    status_stats = db.session.query(Issue.status, db.func.count(Issue.id)).group_by(Issue.status).all()
    
    return render_template('admin.html', 
                         issues=issues, 
                         flagged_issues=flagged_issues,
                         total_issues=total_issues,
                         category_stats=category_stats,
                         status_stats=status_stats)

@app.route('/admin/issue/<int:issue_id>/status', methods=['POST'])
@login_required
def update_issue_status(issue_id):
    """Update issue status (admin only)"""
    if not current_user.is_admin:
        return jsonify({'error': 'Access denied'}), 403
    
    issue = Issue.query.get_or_404(issue_id)
    new_status = request.form.get('status')
    
    if new_status in ['Reported', 'In Progress', 'Resolved', 'Hidden']:
        old_status = issue.status
        issue.status = new_status
        
        # Log status change
        status_log = StatusLog(
            issue_id=issue_id,
            old_status=old_status,
            new_status=new_status,
            changed_by=current_user.id
        )
        db.session.add(status_log)
        db.session.commit()
        
        flash(f'Issue status updated to {new_status}', 'success')
    
    return redirect(url_for('admin_panel'))



@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return render_template('register.html')
        
        # Create new user
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

@app.route('/profile')
@login_required
def profile():
    """User profile page"""
    user_issues = Issue.query.filter_by(user_id=current_user.id).order_by(Issue.created_at.desc()).all()
    return render_template('profile.html', user_issues=user_issues)

@app.route('/delete-profile')
@login_required
def delete_profile():
    """Delete user profile"""
    # Delete user's issues first
    Issue.query.filter_by(user_id=current_user.id).delete()
    
    # Delete user
    db.session.delete(current_user)
    db.session.commit()
    
    logout_user()
    flash('Your profile has been deleted successfully.', 'success')
    return redirect(url_for('index'))

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Forgot password page"""
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        
        if user:
            # In a real app, you would send an email here
            flash('Password reset instructions have been sent to your email.', 'success')
        else:
            flash('Email not found in our records.', 'error')
        
        return redirect(url_for('login'))
    
    return render_template('forgot_password.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create admin user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@civictrack.com',
                password_hash=generate_password_hash('admin123'),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created: username=admin, password=admin123")
    
    app.run(debug=True, host='0.0.0.0', port=5000) 
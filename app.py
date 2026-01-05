from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import csv
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'

# CSV Database Configuration
CSV_FILE = 'users.csv'
CSV_HEADERS = ['id', 'username', 'password_hash', 'role', 'created_at']

# Migrate CSV to include role column
def migrate_csv_with_role():
    import tempfile
    import shutil
    
    temp_file = CSV_FILE + '.tmp'
    try:
        with open(CSV_FILE, 'r') as infile, open(temp_file, 'w', newline='') as outfile:
            reader = csv.DictReader(infile)
            writer = csv.DictWriter(outfile, fieldnames=CSV_HEADERS)
            writer.writeheader()
            
            for row in reader:
                # Add default role 'student' for existing users
                if 'role' not in row:
                    row['role'] = 'student'
                # Ensure all required fields are present
                new_row = {header: row.get(header, '') for header in CSV_HEADERS}
                writer.writerow(new_row)
        
        shutil.move(temp_file, CSV_FILE)
        print(f"Migrated {CSV_FILE} to include role column")
    except Exception as e:
        print(f"Error migrating CSV: {e}")
        if os.path.exists(temp_file):
            os.remove(temp_file)

# Initialize CSV file if it doesn't exist
def init_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(CSV_HEADERS)
        print(f"Created {CSV_FILE} file")
    else:
        # Check if CSV needs migration (if role column is missing)
        with open(CSV_FILE, 'r') as file:
            reader = csv.reader(file)
            headers = next(reader, None)
            if headers and 'role' not in headers:
                # Migrate old CSV format to include role column
                migrate_csv_with_role()

# Get next user ID
def get_next_id():
    if not os.path.exists(CSV_FILE):
        return 1
    with open(CSV_FILE, 'r') as file:
        reader = csv.DictReader(file)
        users = list(reader)
        if not users:
            return 1
        return max(int(user['id']) for user in users) + 1

# Get user by username
def get_user_by_username(username):
    if not os.path.exists(CSV_FILE):
        return None
    with open(CSV_FILE, 'r') as file:
        reader = csv.DictReader(file)
        for user in reader:
            if user['username'] == username:
                return user
    return None

# Check if username exists
def username_exists(username):
    return get_user_by_username(username) is not None

# Add new user
def add_user(username, password_hash, role):
    user_id = get_next_id()
    created_at = datetime.utcnow().isoformat()
    
    with open(CSV_FILE, 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([user_id, username, password_hash, role, created_at])
    
    return {'id': user_id, 'username': username, 'password_hash': password_hash, 'role': role, 'created_at': created_at}

# Initialize Activity Logs CSV
def init_activity_logs():
    if not os.path.exists(ACTIVITY_LOG_FILE):
        with open(ACTIVITY_LOG_FILE, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(ACTIVITY_LOG_HEADERS)

# Initialize Alerts CSV
def init_alerts():
    if not os.path.exists(ALERTS_FILE):
        with open(ALERTS_FILE, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(ALERTS_HEADERS)

# Get next ID for activity logs
def get_next_activity_id():
    if not os.path.exists(ACTIVITY_LOG_FILE):
        return 1
    with open(ACTIVITY_LOG_FILE, 'r') as file:
        reader = csv.DictReader(file)
        logs = list(reader)
        if not logs:
            return 1
        return max(int(log['id']) for log in logs) + 1

# Get next ID for alerts
def get_next_alert_id():
    if not os.path.exists(ALERTS_FILE):
        return 1
    with open(ALERTS_FILE, 'r') as file:
        reader = csv.DictReader(file)
        alerts = list(reader)
        if not alerts:
            return 1
        return max(int(alert['id']) for alert in alerts) + 1

# Get all activity logs
def get_all_activity_logs():
    if not os.path.exists(ACTIVITY_LOG_FILE):
        return []
    with open(ACTIVITY_LOG_FILE, 'r') as file:
        reader = csv.DictReader(file)
        return list(reader)

# Get all alerts
def get_all_alerts(status=None):
    if not os.path.exists(ALERTS_FILE):
        return []
    with open(ALERTS_FILE, 'r') as file:
        reader = csv.DictReader(file)
        alerts = list(reader)
        if status:
            return [alert for alert in alerts if alert.get('status') == status]
        return alerts

# Add activity log
def add_activity_log(user_id, username, activity_type, description, severity='low'):
    log_id = get_next_activity_id()
    timestamp = datetime.utcnow().isoformat()
    with open(ACTIVITY_LOG_FILE, 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([log_id, user_id, username, activity_type, description, timestamp, severity])

# Add alert
def add_alert(user_id, username, alert_type, message, severity='medium'):
    alert_id = get_next_alert_id()
    timestamp = datetime.utcnow().isoformat()
    status = 'pending'
    with open(ALERTS_FILE, 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([alert_id, user_id, username, alert_type, message, severity, timestamp, status])

# Initialize CSV on startup
init_csv()
init_activity_logs()
init_alerts()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember')

        user = get_user_by_username(username)

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user.get('role', 'student')
            if remember:
                session.permanent = True
            flash('Login successful!', 'success')
            
            # Redirect based on role
            role = user.get('role', 'student')
            if role == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            elif role == 'counselor':
                return redirect(url_for('counselor_dashboard'))
            elif role == 'prefect':
                return redirect(url_for('prefect_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        role = request.form.get('role')

        # Validation
        if not username or not password:
            flash('Username and password are required', 'error')
            return render_template('register.html')

        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')

        if not role:
            flash('Please select a role', 'error')
            return render_template('register.html')

        if username_exists(username):
            flash('Username already exists', 'error')
            return render_template('register.html')

        # Create new user
        try:
            password_hash = generate_password_hash(password)
            add_user(username, password_hash, role)
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash('An error occurred. Please try again.', 'error')
    
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please log in to access this page', 'error')
        return redirect(url_for('login'))
    
    # Redirect to role-specific dashboard
    role = session.get('role', 'student')
    if role == 'teacher':
        return redirect(url_for('teacher_dashboard'))
    elif role == 'counselor':
        return redirect(url_for('counselor_dashboard'))
    elif role == 'prefect':
        return redirect(url_for('prefect_dashboard'))
    else:
        return redirect(url_for('student_dashboard'))

# Teacher Dashboard
@app.route('/teacher/dashboard')
def teacher_dashboard():
    if 'user_id' not in session or session.get('role') != 'teacher':
        flash('Access denied. Teacher access required.', 'error')
        return redirect(url_for('login'))
    
    username = session.get('username')
    activity_logs = get_all_activity_logs()
    alerts = get_all_alerts(status='pending')
    
    return render_template('teacher_dashboard.html', 
                         username=username, 
                         activity_logs=activity_logs[-50:],  # Last 50 logs
                         alerts=alerts)

# Student Dashboard (placeholder)
@app.route('/student/dashboard')
def student_dashboard():
    if 'user_id' not in session:
        flash('Please log in to access this page', 'error')
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session.get('username'))

# Counselor Dashboard (placeholder)
@app.route('/counselor/dashboard')
def counselor_dashboard():
    if 'user_id' not in session:
        flash('Please log in to access this page', 'error')
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session.get('username'))

# Prefect Dashboard (placeholder)
@app.route('/prefect/dashboard')
def prefect_dashboard():
    if 'user_id' not in session:
        flash('Please log in to access this page', 'error')
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session.get('username'))

# Teacher - Get Activity Logs (API endpoint)
@app.route('/teacher/api/activity-logs')
def get_activity_logs_api():
    if 'user_id' not in session or session.get('role') != 'teacher':
        return jsonify({'error': 'Access denied'}), 403
    
    logs = get_all_activity_logs()
    return jsonify({'logs': logs[-50:]})

# Teacher - Generate Report
@app.route('/teacher/generate-report', methods=['GET', 'POST'])
def generate_report():
    if 'user_id' not in session or session.get('role') != 'teacher':
        flash('Access denied. Teacher access required.', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        logs = get_all_activity_logs()
        # Generate report data
        report_data = {
            'total_activities': len(logs),
            'timestamp': datetime.utcnow().isoformat(),
            'logs': logs
        }
        flash('Report generated successfully!', 'success')
        return render_template('teacher_report.html', report_data=report_data)
    
    return render_template('teacher_generate_report.html')

# Teacher - View Alert Details
@app.route('/teacher/alert/<alert_id>')
def view_alert_details(alert_id):
    if 'user_id' not in session or session.get('role') != 'teacher':
        flash('Access denied. Teacher access required.', 'error')
        return redirect(url_for('login'))
    
    alerts = get_all_alerts()
    alert = next((a for a in alerts if a['id'] == alert_id), None)
    
    if not alert:
        flash('Alert not found', 'error')
        return redirect(url_for('teacher_dashboard'))
    
    return render_template('teacher_alert_details.html', alert=alert)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)


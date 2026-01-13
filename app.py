from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from databaseonly import get_user_by_username, create_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'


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

        if user and check_password_hash(user["PasswordHash"], password):
            session["user_id"] = user["UserID"]
            session["username"] = user["Username"]
            session["role"] = user["Role"]
            if remember:
                session.permanent = True
            flash('Login successful!', 'success')
            
            # Redirect based on role
            role = user["Role"]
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
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        role = request.form['role']

        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')

        password_hash = generate_password_hash(password)

    try:
        create_user(username, email, password_hash, role)
        flash('Registration successful. Please log in.', 'success')
        return redirect(url_for('login'))
    
    except Exception as e:
        flash('Username already exist. Please try another one.', 'error')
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
        flash('Access denied.', 'error')
        return redirect(url_for('login'))

    return "Teacher Dashboard"

#     if 'user_id' not in session or session.get('role') != 'teacher':
#         flash('Access denied. Teacher access required.', 'error')
#         return redirect(url_for('login'))
    
#     username = session.get('username')
#     activity_logs = get_all_activity_logs()
#     alerts = get_all_alerts(status='pending')
    
#     return render_template('teacher_dashboard.html', 
#                          username=username, 
#                          activity_logs=activity_logs[-50:],  # Last 50 logs
#                          alerts=alerts)

# Student Dashboard (placeholder)
@app.route('/student/dashboard')
def student_dashboard():
    if 'user_id' not in session or session.get('role') != 'student':
        flash('Access denied.', 'error')
        return redirect(url_for('login'))

    return "Student Dashboard"

# Counselor Dashboard (placeholder)
@app.route('/counselor/dashboard')
def counselor_dashboard():
    if 'user_id' not in session or session.get('role') != 'counselor':
        flash('Access denied.', 'error')
        return redirect(url_for('login'))

    return "Counselor Dashboard"


# Prefect Dashboard (placeholder)
@app.route('/prefect/dashboard')
def prefect_dashboard():
    if 'user_id' not in session or session.get('role') != 'prefect':
        flash('Access denied.', 'error')
        return redirect(url_for('login'))

    return "Prefect Dashboard"

# # Teacher - Get Activity Logs (API endpoint)
# @app.route('/teacher/api/activity-logs')
# def get_activity_logs_api():
#     if 'user_id' not in session or session.get('role') != 'teacher':
#         return jsonify({'error': 'Access denied'}), 403
    
#     logs = get_all_activity_logs()
#     return jsonify({'logs': logs[-50:]})

# # Teacher - Generate Report
# @app.route('/teacher/generate-report', methods=['GET', 'POST'])
# def generate_report():
#     if 'user_id' not in session or session.get('role') != 'teacher':
#         flash('Access denied. Teacher access required.', 'error')
#         return redirect(url_for('login'))
    
#     if request.method == 'POST':
#         logs = get_all_activity_logs()
#         # Generate report data
#         report_data = {
#             'total_activities': len(logs),
#             'timestamp': datetime.utcnow().isoformat(),
#             'logs': logs
#         }
#         flash('Report generated successfully!', 'success')
#         return render_template('teacher_report.html', report_data=report_data)
    
#     return render_template('teacher_generate_report.html')

# # Teacher - View Alert Details
# @app.route('/teacher/alert/<alert_id>')
# def view_alert_details(alert_id):
#     if 'user_id' not in session or session.get('role') != 'teacher':
#         flash('Access denied. Teacher access required.', 'error')
#         return redirect(url_for('login'))
    
#     alerts = get_all_alerts()
#     alert = next((a for a in alerts if a['id'] == alert_id), None)
    
#     if not alert:
#         flash('Alert not found', 'error')
#         return redirect(url_for('teacher_dashboard'))
    
#     return render_template('teacher_alert_details.html', alert=alert)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
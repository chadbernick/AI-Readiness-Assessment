"""
AI Readiness Assessment Tool
Main Flask Application
"""

import os
import sqlite3
import hashlib
import json
import secrets
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import plotly.graph_objects as go
import plotly.express as px
from plotly.utils import PlotlyJSONEncoder

from rubric_config import (
    get_rubric, calculate_weighted_average, check_pass_criteria,
    DIMENSION_WEIGHTS, BUILDER_CATEGORIES, BUSINESS_USER_CATEGORIES, MANAGER_CATEGORIES
)
from assessment_questions import (
    get_questions_for_role, calculate_category_score, get_level_description
)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

DATABASE = 'ai_readiness.db'

def get_db():
    """Get database connection"""
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    """Initialize database with schema"""
    db = get_db()
    with open('schema.sql', 'r') as f:
        db.executescript(f.read())
    db.commit()
    db.close()

def extract_domain(email):
    """Extract domain from email address"""
    return email.split('@')[1].lower()

def is_pe_admin_domain(domain):
    """Check if domain has PE admin privileges (cterminal.com and subdomains)"""
    return domain == 'cterminal.com' or domain.endswith('.cterminal.com')

def get_parent_domain(domain):
    """Get parent domain (e.g., sub.cterminal.com -> cterminal.com)"""
    parts = domain.split('.')
    if len(parts) > 2:
        return '.'.join(parts[-2:])
    return domain

def can_view_company(user_domain, target_company_domain):
    """Check if user can view a target company's data"""
    # Same company
    if user_domain == target_company_domain:
        return True

    # PE admin domain can see all companies
    if is_pe_admin_domain(user_domain):
        # Can see own subdomains and other companies
        parent = get_parent_domain(target_company_domain)
        return parent == 'cterminal.com' or True  # Can see all for now

    return False

def get_or_create_company(domain):
    """Get existing company or create new one based on email domain"""
    db = get_db()
    cursor = db.cursor()

    # Check if company exists
    cursor.execute('SELECT id FROM companies WHERE domain = ?', (domain,))
    result = cursor.fetchone()

    if result:
        company_id = result[0]
    else:
        # Create new company
        cursor.execute('INSERT INTO companies (domain, name) VALUES (?, ?)',
                      (domain, domain.split('.')[0].title()))
        company_id = cursor.lastrowid
        db.commit()

    db.close()
    return company_id

def require_pe_admin(f):
    """Decorator to require PE Admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT system_role, status FROM users WHERE id = ?", (session['user_id'],))
        result = cursor.fetchone()
        db.close()

        if not result or result[0] != 'pe_admin':
            return redirect(url_for('unauthorized'))

        if result[1] != 'active':
            flash('Your account has been disabled. Contact your administrator.', 'error')
            return redirect(url_for('logout'))

        return f(*args, **kwargs)
    return decorated_function

def require_company_admin_or_pe_admin(f):
    """Decorator to require Company Admin or PE Admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT system_role, status FROM users WHERE id = ?", (session['user_id'],))
        result = cursor.fetchone()
        db.close()

        if not result or result[0] not in ('pe_admin', 'company_admin'):
            return redirect(url_for('unauthorized'))

        if result[1] != 'active':
            flash('Your account has been disabled. Contact your administrator.', 'error')
            return redirect(url_for('logout'))

        return f(*args, **kwargs)
    return decorated_function

def require_active_user(f):
    """Decorator to require an active user account"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT status FROM users WHERE id = ?", (session['user_id'],))
        result = cursor.fetchone()
        db.close()

        if not result or result[0] != 'active':
            flash('Your account has been disabled. Contact your administrator.', 'error')
            return redirect(url_for('logout'))

        return f(*args, **kwargs)
    return decorated_function

def generate_invitation_token():
    """Generate secure random invitation token"""
    return secrets.token_urlsafe(32)

def send_invitation_email(email, token, inviter_name, company_name):
    """Send invitation email (stub for now, implement with real email later)"""
    # For now, just log the invitation URL
    invite_url = url_for('accept_invitation', token=token, _external=True)
    print(f"\n{'='*60}")
    print(f"INVITATION SENT")
    print(f"{'='*60}")
    print(f"To: {email}")
    print(f"From: {inviter_name}")
    print(f"Company: {company_name}")
    print(f"Invitation URL: {invite_url}")
    print(f"{'='*60}\n")
    return invite_url

@app.route('/')
def index():
    """Landing page"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        email = request.form['email'].lower().strip()
        password = request.form['password']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        role = request.form['role']

        db = get_db()
        cursor = db.cursor()

        # Check if user exists
        cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
        if cursor.fetchone():
            flash('Email already registered', 'error')
            db.close()
            return redirect(url_for('register'))

        # Get or create company based on email domain
        domain = extract_domain(email)
        company_id = get_or_create_company(domain)

        # Create user
        password_hash = generate_password_hash(password)
        cursor.execute('''
            INSERT INTO users (email, password_hash, first_name, last_name, role, company_id)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (email, password_hash, first_name, last_name, role, company_id))

        db.commit()
        db.close()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form['email'].lower().strip()
        password = request.form['password']

        db = get_db()
        cursor = db.cursor()

        cursor.execute('''
            SELECT u.id, u.password_hash, u.first_name, u.role, u.company_id, u.is_pe_admin,
                   c.domain, u.theme, u.system_role, u.status
            FROM users u
            JOIN companies c ON u.company_id = c.id
            WHERE u.email = ?
        ''', (email,))
        user = cursor.fetchone()

        if user and check_password_hash(user[1], password):
            # Check if account is disabled
            if user[9] != 'active':
                db.close()
                flash('Your account has been disabled. Contact your administrator.', 'error')
                return redirect(url_for('login'))

            user_domain = user[6]
            session['user_id'] = user[0]
            session['first_name'] = user[2]
            session['role'] = user[3]
            session['company_id'] = user[4]
            session['user_domain'] = user_domain
            session['theme'] = user[7] if user[7] else 'dark'  # Default to dark theme
            session['system_role'] = user[8] if user[8] else 'user'
            session['status'] = user[9] if user[9] else 'active'

            # Automatically grant PE admin to cterminal.com users
            session['is_pe_admin'] = bool(user[5]) or is_pe_admin_domain(user_domain) or (user[8] == 'pe_admin')

            # Update last login time
            cursor.execute('UPDATE users SET last_login_at = CURRENT_TIMESTAMP WHERE id = ?', (user[0],))
            db.commit()

            db.close()
            return redirect(url_for('dashboard'))
        else:
            db.close()
            flash('Invalid email or password', 'error')

    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    return redirect(url_for('index'))

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    """User profile and settings"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor()

    if request.method == 'POST':
        # Update theme preference
        theme = request.form.get('theme', 'dark')

        cursor.execute('UPDATE users SET theme = ? WHERE id = ?',
                      (theme, session['user_id']))
        db.commit()

        # Update session
        session['theme'] = theme

        flash(f'Theme updated to {theme} mode', 'success')
        db.close()
        return redirect(url_for('profile'))

    # Get user info
    cursor.execute('''
        SELECT u.email, u.first_name, u.last_name, u.role, c.name, c.domain, u.theme
        FROM users u
        JOIN companies c ON u.company_id = c.id
        WHERE u.id = ?
    ''', (session['user_id'],))

    user = cursor.fetchone()
    db.close()

    return render_template('profile.html', user=user)

@app.route('/dashboard')
def dashboard():
    """Main dashboard"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor()

    # Check if PE admin
    is_pe_admin = session.get('system_role') == 'pe_admin'

    # Get selected company ID from query param (for PE admin company selector)
    selected_company_id = request.args.get('company_id', type=int)

    # PE admin dashboard logic
    if is_pe_admin:
        # Get all companies for dropdown selector
        cursor.execute('SELECT id, name FROM companies ORDER BY name')
        all_companies = cursor.fetchall()

        if selected_company_id:
            # PE admin viewing a specific company
            cursor.execute('SELECT name, domain FROM companies WHERE id = ?', (selected_company_id,))
            company = cursor.fetchone()

            # Get user's recent assessments for this company
            cursor.execute('''
                SELECT assessment_month, role_type, submitted_at
                FROM assessments
                WHERE company_id = ?
                ORDER BY submitted_at DESC
                LIMIT 5
            ''', (selected_company_id,))
            recent_assessments = cursor.fetchall()

            # Get company OARS scores over time
            cursor.execute('''
                SELECT assessment_month, overall_oars, builder_avg, business_user_avg, manager_avg
                FROM oars_scores
                WHERE company_id = ?
                ORDER BY assessment_month DESC
                LIMIT 12
            ''', (selected_company_id,))
            oars_history = cursor.fetchall()

            # Calculate metrics for selected company
            metrics = calculate_ai_readiness_metrics(selected_company_id)
        else:
            # PE admin viewing portfolio aggregate
            company = {'name': 'Portfolio Overview', 'domain': 'All Companies'}
            recent_assessments = []  # No individual assessments in aggregate view
            oars_history = []  # Will show in metrics chart instead

            # Calculate portfolio-wide metrics
            metrics = calculate_portfolio_metrics()

        db.close()
    else:
        # Regular user dashboard logic
        all_companies = None  # No company selector for regular users

        # Get company info
        cursor.execute('SELECT name, domain FROM companies WHERE id = ?', (session['company_id'],))
        company = cursor.fetchone()

        # Get user's recent assessments
        cursor.execute('''
            SELECT assessment_month, role_type, submitted_at
            FROM assessments
            WHERE user_id = ?
            ORDER BY submitted_at DESC
            LIMIT 5
        ''', (session['user_id'],))
        recent_assessments = cursor.fetchall()

        # Get company OARS scores over time
        cursor.execute('''
            SELECT assessment_month, overall_oars, builder_avg, business_user_avg, manager_avg
            FROM oars_scores
            WHERE company_id = ?
            ORDER BY assessment_month DESC
            LIMIT 12
        ''', (session['company_id'],))
        oars_history = cursor.fetchall()

        db.close()

        # Calculate AI readiness metrics
        metrics = calculate_ai_readiness_metrics(session['company_id'])

    # Create metric trend visualizations
    metrics_plot = None
    if metrics.get('history') and len(metrics['history']['months']) > 0:
        fig = go.Figure()

        # Add traces for each metric trend
        fig.add_trace(go.Scatter(
            x=metrics['history']['months'],
            y=metrics['history']['overall'],
            mode='lines+markers',
            name='Overall OARS',
            line=dict(color='#06b6d4', width=3),
            marker=dict(size=8)
        ))

        fig.update_layout(
            title='AI Readiness Trend (Last 6 Months)',
            xaxis_title='Month',
            yaxis_title='Score (0-4)',
            yaxis_range=[0, 4],
            hovermode='x unified',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#94a3b8'),
            height=300,
            margin=dict(l=40, r=20, t=40, b=40)
        )

        metrics_plot = json.dumps(fig, cls=PlotlyJSONEncoder)

    return render_template('dashboard.html',
                         company=company,
                         recent_assessments=recent_assessments,
                         oars_history=oars_history,
                         metrics=metrics,
                         metrics_plot=metrics_plot,
                         is_pe_admin=is_pe_admin,
                         all_companies=all_companies,
                         selected_company_id=selected_company_id)

@app.route('/assessment/new/<role_type>')
def new_assessment(role_type):
    """Start new assessment for a specific role"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if role_type not in ['builder', 'business_user', 'manager']:
        flash('Invalid role type', 'error')
        return redirect(url_for('dashboard'))

    rubric = get_rubric(role_type)
    current_month = datetime.now().strftime('%Y-%m')

    return render_template('assessment_form.html',
                         role_type=role_type,
                         rubric=rubric,
                         current_month=current_month)

@app.route('/assessment/wizard/<role_type>')
def wizard_assessment(role_type):
    """Start wizard-based assessment"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if role_type not in ['builder', 'business_user', 'manager']:
        flash('Invalid role type', 'error')
        return redirect(url_for('dashboard'))

    questions = get_questions_for_role(role_type)
    current_month = datetime.now().strftime('%Y-%m')

    return render_template('wizard_assessment.html',
                         role_type=role_type,
                         questions=questions,
                         current_month=current_month)

@app.route('/assessment/wizard/submit', methods=['POST'])
def submit_wizard_assessment():
    """Submit wizard-based assessment"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.json
    role_type = data['role_type']
    answers = data['answers']  # {category_name: [points, points, ...]}
    assessment_month = data.get('assessment_month', datetime.now().strftime('%Y-%m'))

    # Calculate scores from answers
    scores = {}
    rubric = get_rubric(role_type)

    for category_name, answer_points in answers.items():
        calculated_score = calculate_category_score(answer_points)
        weight = rubric[category_name]['weight']

        scores[category_name] = {
            'score': calculated_score,
            'evidence_text': f'Calculated from {len(answer_points)} questions',
            'evidence_links': []
        }

    # Save assessment same as regular submission
    db = get_db()
    cursor = db.cursor()

    # Check if assessment already exists for this month
    cursor.execute('''
        SELECT id FROM assessments
        WHERE user_id = ? AND assessment_month = ? AND role_type = ?
    ''', (session['user_id'], assessment_month, role_type))

    existing = cursor.fetchone()
    if existing:
        # Update existing
        assessment_id = existing[0]
        cursor.execute('DELETE FROM category_scores WHERE assessment_id = ?', (assessment_id,))
    else:
        # Create new assessment
        cursor.execute('''
            INSERT INTO assessments (user_id, company_id, role_type, assessment_month)
            VALUES (?, ?, ?, ?)
        ''', (session['user_id'], session['company_id'], role_type, assessment_month))
        assessment_id = cursor.lastrowid

    # Insert category scores
    for category_name, score_data in scores.items():
        weight = rubric[category_name]['weight']
        cursor.execute('''
            INSERT INTO category_scores
            (assessment_id, category_name, score, weight, evidence_text, evidence_links)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (assessment_id, category_name, score_data['score'], weight,
              score_data['evidence_text'],
              json.dumps(score_data.get('evidence_links', []))))

    db.commit()

    # Recompute OARS for this company/month
    recompute_oars(session['company_id'], assessment_month, db)

    db.close()

    return jsonify({'success': True, 'assessment_id': assessment_id})

@app.route('/assessment/submit', methods=['POST'])
def submit_assessment():
    """Submit completed assessment"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.json
    role_type = data['role_type']
    scores = data['scores']  # {category_name: {score: int, evidence_text: str, evidence_links: [str]}}
    assessment_month = data.get('assessment_month', datetime.now().strftime('%Y-%m'))

    db = get_db()
    cursor = db.cursor()

    # Check if assessment already exists for this month
    cursor.execute('''
        SELECT id FROM assessments
        WHERE user_id = ? AND assessment_month = ? AND role_type = ?
    ''', (session['user_id'], assessment_month, role_type))

    existing = cursor.fetchone()
    if existing:
        # Update existing
        assessment_id = existing[0]
        cursor.execute('DELETE FROM category_scores WHERE assessment_id = ?', (assessment_id,))
    else:
        # Create new assessment
        cursor.execute('''
            INSERT INTO assessments (user_id, company_id, role_type, assessment_month)
            VALUES (?, ?, ?, ?)
        ''', (session['user_id'], session['company_id'], role_type, assessment_month))
        assessment_id = cursor.lastrowid

    # Insert category scores
    rubric = get_rubric(role_type)
    for category_name, score_data in scores.items():
        weight = rubric[category_name]['weight']
        cursor.execute('''
            INSERT INTO category_scores
            (assessment_id, category_name, score, weight, evidence_text, evidence_links)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (assessment_id, category_name, score_data['score'], weight,
              score_data.get('evidence_text', ''),
              json.dumps(score_data.get('evidence_links', []))))

    db.commit()

    # Recompute OARS for this company/month
    recompute_oars(session['company_id'], assessment_month, db)

    db.close()

    return jsonify({'success': True, 'assessment_id': assessment_id})

def recompute_oars(company_id, assessment_month, db=None):
    """Recompute OARS score for a company in a given month"""
    should_close = False
    if db is None:
        db = get_db()
        should_close = True

    cursor = db.cursor()

    # Get all assessments for this company/month
    cursor.execute('''
        SELECT a.role_type, cs.category_name, cs.score, cs.weight
        FROM assessments a
        JOIN category_scores cs ON a.id = cs.assessment_id
        WHERE a.company_id = ? AND a.assessment_month = ?
    ''', (company_id, assessment_month))

    results = cursor.fetchall()

    # Group by role type
    role_scores = {'builder': {}, 'business_user': {}, 'manager': {}}
    for row in results:
        role_type = row[0]
        category = row[1]
        score = row[2]

        if category not in role_scores[role_type]:
            role_scores[role_type][category] = []
        role_scores[role_type][category].append(score)

    # Calculate averages per category per role
    role_averages = {}
    for role_type, categories in role_scores.items():
        rubric = get_rubric(role_type)
        category_avgs = {}
        for category, score_list in categories.items():
            if score_list:
                category_avgs[category] = sum(score_list) / len(score_list)

        if category_avgs:
            role_averages[role_type] = calculate_weighted_average(category_avgs, rubric)
        else:
            role_averages[role_type] = 0

    # Calculate overall OARS
    overall_oars = (
        role_averages.get('builder', 0) * DIMENSION_WEIGHTS['builder'] +
        role_averages.get('business_user', 0) * DIMENSION_WEIGHTS['business_user'] +
        role_averages.get('manager', 0) * DIMENSION_WEIGHTS['manager']
    )

    # Store or update OARS
    cursor.execute('''
        INSERT OR REPLACE INTO oars_scores
        (company_id, assessment_month, builder_avg, business_user_avg, manager_avg, overall_oars)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (company_id, assessment_month,
          role_averages.get('builder', 0),
          role_averages.get('business_user', 0),
          role_averages.get('manager', 0),
          overall_oars))

    db.commit()

    if should_close:
        db.close()

def calculate_ai_readiness_metrics(company_id):
    """
    Calculate comprehensive AI readiness metrics for PE firm dashboard
    Returns a dictionary of metrics with current values and trends
    """
    db = get_db()
    cursor = db.cursor()

    metrics = {}

    # Get total users in company
    cursor.execute('SELECT COUNT(*) FROM users WHERE company_id = ?', (company_id,))
    total_users = cursor.fetchone()[0]

    # Get users with assessments
    cursor.execute('''
        SELECT COUNT(DISTINCT user_id)
        FROM assessments
        WHERE company_id = ?
    ''', (company_id,))
    users_with_assessments = cursor.fetchone()[0]

    # 1. AI Adoption Rate (0-100%)
    if total_users > 0:
        adoption_rate = (users_with_assessments / total_users) * 100
    else:
        adoption_rate = 0
    metrics['ai_adoption_rate'] = round(adoption_rate, 1)

    # 2. AI Velocity (trend indicator, -100 to +100)
    # Get last 3 months of OARS scores
    cursor.execute('''
        SELECT assessment_month, overall_oars
        FROM oars_scores
        WHERE company_id = ?
        ORDER BY assessment_month DESC
        LIMIT 3
    ''', (company_id,))
    recent_oars = cursor.fetchall()

    if len(recent_oars) >= 2:
        # Calculate month-over-month change
        latest_score = recent_oars[0][1]
        previous_score = recent_oars[-1][1]

        if previous_score > 0:
            velocity = ((latest_score - previous_score) / previous_score) * 100
        else:
            velocity = 0
    else:
        velocity = 0
    metrics['ai_velocity'] = round(velocity, 1)

    # 3. Risk Score (0-100, lower is better)
    # Based on inverse of governance-related categories
    # We'll use manager scores as proxy for governance readiness
    cursor.execute('''
        SELECT AVG(manager_avg)
        FROM oars_scores
        WHERE company_id = ?
        ORDER BY assessment_month DESC
        LIMIT 1
    ''', (company_id,))
    result = cursor.fetchone()
    manager_avg = result[0] if result and result[0] else 0

    # Risk score: inverse of governance readiness (higher manager score = lower risk)
    # Scale from 0-4 to 100-0
    risk_score = 100 - ((manager_avg / 4.0) * 100)
    metrics['risk_score'] = round(risk_score, 1)

    # 4. ROI Readiness (0-100%)
    # Based on business user + manager scores combined
    cursor.execute('''
        SELECT AVG(business_user_avg), AVG(manager_avg)
        FROM oars_scores
        WHERE company_id = ?
        ORDER BY assessment_month DESC
        LIMIT 1
    ''', (company_id,))
    result = cursor.fetchone()
    business_avg = result[0] if result and result[0] else 0
    manager_avg = result[1] if result and result[1] else 0

    roi_readiness = ((business_avg + manager_avg) / 2 / 4.0) * 100
    metrics['roi_readiness'] = round(roi_readiness, 1)

    # 5. Talent Readiness (0-100%)
    # Average of all user assessment scores
    cursor.execute('''
        SELECT AVG(cs.score)
        FROM assessments a
        JOIN category_scores cs ON a.id = cs.assessment_id
        WHERE a.company_id = ?
    ''', (company_id,))
    result = cursor.fetchone()
    avg_score = result[0] if result and result[0] else 0

    talent_readiness = (avg_score / 4.0) * 100
    metrics['talent_readiness'] = round(talent_readiness, 1)

    # 6. Innovation Index (0-100)
    # Based on assessment frequency + advanced (L3/L4) scores
    cursor.execute('''
        SELECT COUNT(DISTINCT assessment_month)
        FROM assessments
        WHERE company_id = ?
    ''', (company_id,))
    assessment_frequency = cursor.fetchone()[0]

    # Get percentage of L3/L4 scores
    cursor.execute('''
        SELECT
            SUM(CASE WHEN cs.score >= 3 THEN 1 ELSE 0 END) * 1.0 / COUNT(*) as advanced_ratio
        FROM assessments a
        JOIN category_scores cs ON a.id = cs.assessment_id
        WHERE a.company_id = ?
    ''', (company_id,))
    result = cursor.fetchone()
    advanced_ratio = result[0] if result and result[0] else 0

    # Innovation index: weighted combination of frequency and advanced scores
    frequency_score = min(assessment_frequency * 10, 50)  # Cap at 50
    advanced_score = advanced_ratio * 50  # Max 50
    innovation_index = frequency_score + advanced_score
    metrics['innovation_index'] = round(innovation_index, 1)

    # Calculate trend indicators (vs previous month)
    cursor.execute('''
        SELECT assessment_month, overall_oars
        FROM oars_scores
        WHERE company_id = ?
        ORDER BY assessment_month DESC
        LIMIT 2
    ''', (company_id,))
    trend_data = cursor.fetchall()

    if len(trend_data) >= 2:
        current_oars = trend_data[0][1]
        previous_oars = trend_data[1][1]

        if previous_oars > 0:
            trend_change = ((current_oars - previous_oars) / previous_oars) * 100
        else:
            trend_change = 0
        metrics['trend_change'] = round(trend_change, 1)
    else:
        metrics['trend_change'] = 0

    # Get historical data for sparklines (last 6 months)
    cursor.execute('''
        SELECT assessment_month, overall_oars, builder_avg, business_user_avg, manager_avg
        FROM oars_scores
        WHERE company_id = ?
        ORDER BY assessment_month DESC
        LIMIT 6
    ''', (company_id,))
    history = cursor.fetchall()

    # Reverse to get chronological order
    history = list(reversed(history))

    metrics['history'] = {
        'months': [row[0] for row in history],
        'overall': [round(row[1], 2) if row[1] is not None else 0 for row in history],
        'builder': [round(row[2], 2) if row[2] is not None else 0 for row in history],
        'business_user': [round(row[3], 2) if row[3] is not None else 0 for row in history],
        'manager': [round(row[4], 2) if row[4] is not None else 0 for row in history]
    }

    db.close()
    return metrics

def calculate_portfolio_metrics():
    """Calculate aggregate AI readiness metrics across ALL portfolio companies for PE admin"""
    db = get_db()
    cursor = db.cursor()

    metrics = {
        'current_oars': 0,
        'builder_avg': 0,
        'business_avg': 0,
        'manager_avg': 0,
        'total_companies': 0,
        'companies_with_data': 0,
        'ai_adoption_rate': 0,
        'ai_velocity': 0,
        'risk_score': 50,
        'roi_readiness': 0,
        'talent_readiness': 0,
        'innovation_index': 0,
        'trend_change': 0,
        'history': {'months': [], 'overall': [], 'builder': [], 'business_user': [], 'manager': []}
    }

    # Get current month's portfolio-wide averages
    cursor.execute('''
        SELECT AVG(overall_oars), AVG(builder_avg), AVG(business_user_avg), AVG(manager_avg),
               COUNT(DISTINCT company_id)
        FROM oars_scores
        WHERE assessment_month = (SELECT MAX(assessment_month) FROM oars_scores)
    ''')
    current = cursor.fetchone()

    if current and current[0] is not None:
        metrics['current_oars'] = round(current[0], 2)
        metrics['builder_avg'] = round(current[1], 2) if current[1] is not None else 0
        metrics['business_avg'] = round(current[2], 2) if current[2] is not None else 0
        metrics['manager_avg'] = round(current[3], 2) if current[3] is not None else 0
        metrics['companies_with_data'] = current[4] or 0

    # Get total number of companies and users
    cursor.execute('SELECT COUNT(*) FROM companies')
    metrics['total_companies'] = cursor.fetchone()[0]

    # Calculate AI Adoption Rate (% of users with assessments)
    cursor.execute('SELECT COUNT(DISTINCT id) FROM users WHERE status = "active"')
    total_users = cursor.fetchone()[0] or 0

    cursor.execute('SELECT COUNT(DISTINCT user_id) FROM assessments')
    users_with_assessments = cursor.fetchone()[0] or 0

    if total_users > 0:
        metrics['ai_adoption_rate'] = round((users_with_assessments / total_users) * 100, 1)

    # Calculate AI Velocity (trend over last 3 months)
    cursor.execute('''
        SELECT assessment_month, AVG(overall_oars)
        FROM oars_scores
        GROUP BY assessment_month
        ORDER BY assessment_month DESC
        LIMIT 3
    ''')
    recent_oars = cursor.fetchall()

    if len(recent_oars) >= 2:
        latest_score = recent_oars[0][1] if recent_oars[0][1] else 0
        previous_score = recent_oars[-1][1] if recent_oars[-1][1] else 0

        if previous_score > 0:
            velocity = ((latest_score - previous_score) / previous_score) * 100
            metrics['ai_velocity'] = round(velocity, 1)
            metrics['trend_change'] = round(velocity, 1)

    # Calculate Risk Score (inverse of manager scores)
    if metrics['manager_avg'] > 0:
        metrics['risk_score'] = round(100 - ((metrics['manager_avg'] / 4.0) * 100), 1)

    # Calculate ROI Readiness
    roi_score = (metrics['business_avg'] + metrics['manager_avg']) / 2
    metrics['roi_readiness'] = round((roi_score / 4.0) * 100, 1)

    # Calculate Talent Readiness (based on builder scores)
    if metrics['builder_avg'] > 0:
        metrics['talent_readiness'] = round((metrics['builder_avg'] / 4.0) * 100, 1)

    # Calculate Innovation Index (overall OARS as percentage)
    if metrics['current_oars'] > 0:
        metrics['innovation_index'] = round((metrics['current_oars'] / 4.0) * 100, 1)

    # Get historical trend (last 6 months, portfolio-wide averages)
    cursor.execute('''
        SELECT assessment_month,
               AVG(overall_oars), AVG(builder_avg), AVG(business_user_avg), AVG(manager_avg)
        FROM oars_scores
        GROUP BY assessment_month
        ORDER BY assessment_month DESC
        LIMIT 6
    ''')
    history = cursor.fetchall()

    # Reverse to get chronological order
    history = list(reversed(history))

    metrics['history'] = {
        'months': [row[0] for row in history],
        'overall': [round(row[1], 2) if row[1] is not None else 0 for row in history],
        'builder': [round(row[2], 2) if row[2] is not None else 0 for row in history],
        'business_user': [round(row[3], 2) if row[3] is not None else 0 for row in history],
        'manager': [round(row[4], 2) if row[4] is not None else 0 for row in history]
    }

    db.close()
    return metrics

@app.route('/heatmap/<role_type>')
def heatmap(role_type):
    """Generate heatmap visualization for a role type with enhanced metrics"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor()

    # Get latest assessments with team info
    cursor.execute('''
        SELECT DISTINCT assessment_month
        FROM assessments
        WHERE company_id = ? AND role_type = ?
        ORDER BY assessment_month DESC
        LIMIT 1
    ''', (session['company_id'], role_type))

    latest_month_row = cursor.fetchone()
    if not latest_month_row:
        db.close()
        flash('No assessments found', 'info')
        return redirect(url_for('dashboard'))

    latest_month = latest_month_row[0]

    # Get all category scores for this role/month
    cursor.execute('''
        SELECT u.first_name, u.last_name, cs.category_name, cs.score
        FROM assessments a
        JOIN users u ON a.user_id = u.id
        JOIN category_scores cs ON a.id = cs.assessment_id
        WHERE a.company_id = ? AND a.role_type = ? AND a.assessment_month = ?
        ORDER BY u.last_name, u.first_name
    ''', (session['company_id'], role_type, latest_month))

    results = cursor.fetchall()

    # Get total users count for coverage
    cursor.execute('''
        SELECT COUNT(DISTINCT user_id)
        FROM assessments
        WHERE company_id = ? AND role_type = ? AND assessment_month = ?
    ''', (session['company_id'], role_type, latest_month))

    total_users = cursor.fetchone()[0]
    db.close()

    # Build data structure for heatmap
    user_scores = {}
    categories_list = []
    category_totals = {}

    for row in results:
        user_name = f"{row[0]} {row[1]}"
        category = row[2]
        score = row[3]

        if user_name not in user_scores:
            user_scores[user_name] = {}
        user_scores[user_name][category] = score

        if category not in categories_list:
            categories_list.append(category)
            category_totals[category] = []

        category_totals[category].append(score)

    # Calculate metrics for summary cards
    all_scores = [score for user_data in user_scores.values() for score in user_data.values()]
    team_average = round(sum(all_scores) / len(all_scores), 1) if all_scores else 0

    # Category statistics
    category_stats = []
    for category in categories_list:
        scores = category_totals[category]
        avg_score = round(sum(scores) / len(scores), 1) if scores else 0
        level = int(avg_score)

        # Determine color based on level
        color_map = {
            0: '#ef4444',  # Red
            1: '#f97316',  # Orange
            2: '#eab308',  # Yellow
            3: '#22c55e',  # Green
            4: '#8b5cf6'   # Purple
        }
        color = color_map.get(level, '#94a3b8')

        category_stats.append({
            'name': category,
            'score': avg_score,
            'level': level,
            'color': color
        })

    # Sort to find strongest/weakest
    category_stats.sort(key=lambda x: x['score'], reverse=True)

    strongest_category = category_stats[0] if category_stats else {'name': 'N/A', 'score': 0}
    weakest_category = category_stats[-1] if category_stats else {'name': 'N/A', 'score': 0}

    # Determine insight type and text
    if team_average >= 3.0:
        insight_type = 'success'
        insight_text = f'Excellent performance! Team is operating at an Advanced level with strong capabilities across most categories.'
    elif team_average >= 2.0:
        insight_type = 'info'
        insight_text = f'Good progress! Team has reached Practitioner level with consistent application of AI practices.'
    elif team_average >= 1.0:
        insight_type = 'warning'
        insight_text = f'Building foundation. Team is at Novice level with growing awareness and occasional AI use.'
    else:
        insight_type = 'danger'
        insight_text = f'Early stage. Focus on building awareness and establishing basic AI capabilities.'

    # Calculate coverage percentage (assuming some expected total)
    coverage_percentage = 100  # All assessed users are counted

    metrics = {
        'team_average': team_average,
        'strongest_category': strongest_category,
        'weakest_category': weakest_category,
        'coverage_percentage': coverage_percentage,
        'total_users': total_users,
        'insight_type': insight_type,
        'insight_text': insight_text,
        'category_stats': category_stats
    }

    # Create matrix for heatmap
    users = list(user_scores.keys())
    z_data = []

    for user in users:
        row_data = [user_scores[user].get(cat, 0) for cat in categories_list]
        z_data.append(row_data)

    # Create Plotly heatmap
    fig = go.Figure(data=go.Heatmap(
        z=z_data,
        x=categories_list,
        y=users,
        colorscale='Viridis',
        zmin=0,
        zmax=4,
        colorbar=dict(title="Score (L0-4)")
    ))

    fig.update_layout(
        title=f"{role_type.replace('_', ' ').title()} - Category Scores by Team Member",
        xaxis_title="Categories",
        yaxis_title="Team Members",
        height=max(400, len(users) * 40),
        xaxis={'tickangle': -45}
    )

    plot_json = json.dumps(fig, cls=PlotlyJSONEncoder)

    return render_template('heatmap.html',
                         role_type=role_type,
                         plot_json=plot_json,
                         assessment_month=latest_month,
                         metrics=metrics)

@app.route('/trends')
def trends():
    """Show trends over time with enhanced metrics"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    db = get_db()
    cursor = db.cursor()

    # PE admins see portfolio-wide aggregate data
    # Regular users see only their company data
    if session.get('system_role') == 'pe_admin':
        cursor.execute('''
            SELECT assessment_month,
                   AVG(overall_oars) as overall_oars,
                   AVG(builder_avg) as builder_avg,
                   AVG(business_user_avg) as business_user_avg,
                   AVG(manager_avg) as manager_avg
            FROM oars_scores
            GROUP BY assessment_month
            ORDER BY assessment_month ASC
        ''')
    else:
        cursor.execute('''
            SELECT assessment_month, overall_oars, builder_avg, business_user_avg, manager_avg
            FROM oars_scores
            WHERE company_id = ?
            ORDER BY assessment_month ASC
        ''', (session['company_id'],))

    data = cursor.fetchall()

    if not data:
        db.close()
        flash('No historical data available yet', 'info')
        return redirect(url_for('dashboard'))

    months = [row[0] for row in data]
    overall = [row[1] for row in data]
    builders = [row[2] for row in data]
    business = [row[3] for row in data]
    managers = [row[4] for row in data]

    # Calculate metrics for summary cards
    current_oars = overall[-1]
    current_builder = builders[-1]
    current_business = business[-1]
    current_manager = managers[-1]

    # Calculate trend direction
    if len(overall) >= 2:
        previous_oars = overall[-2]
        change = current_oars - previous_oars
        trend_percentage = abs(round((change / previous_oars * 100) if previous_oars > 0 else 0, 1))

        if change > 0.1:
            trend_direction = 'up'
            trend_text = f'Up from last month'
        elif change < -0.1:
            trend_direction = 'down'
            trend_text = f'Down from last month'
        else:
            trend_direction = 'stable'
            trend_text = 'Stable performance'
    else:
        trend_direction = 'stable'
        trend_percentage = 0
        trend_text = 'First assessment'

    # Get category statistics for highest/lowest
    cursor.execute('''
        SELECT category_name, AVG(score) as avg_score
        FROM category_scores cs
        JOIN assessments a ON cs.assessment_id = a.id
        WHERE a.company_id = ? AND a.assessment_month = ?
        GROUP BY category_name
        ORDER BY avg_score DESC
    ''', (session['company_id'], months[-1]))

    category_data = cursor.fetchall()
    db.close()

    if category_data:
        highest_category = {'name': category_data[0][0], 'score': round(category_data[0][1], 1)}
        lowest_category = {'name': category_data[-1][0], 'score': round(category_data[-1][1], 1)}
    else:
        highest_category = {'name': 'N/A', 'score': 0}
        lowest_category = {'name': 'N/A', 'score': 0}

    metrics = {
        'current_oars': current_oars,
        'builder_avg': current_builder,
        'business_avg': current_business,
        'manager_avg': current_manager,
        'trend_direction': trend_direction,
        'trend_percentage': trend_percentage,
        'trend_text': trend_text,
        'highest_category': highest_category,
        'lowest_category': lowest_category
    }

    # Create Plotly figure
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=months, y=overall, mode='lines+markers', name='Overall OARS'))
    fig.add_trace(go.Scatter(x=months, y=builders, mode='lines+markers', name='Builders'))
    fig.add_trace(go.Scatter(x=months, y=business, mode='lines+markers', name='Business Users'))
    fig.add_trace(go.Scatter(x=months, y=managers, mode='lines+markers', name='Managers'))

    fig.update_layout(
        title='AI Readiness Scores Over Time',
        xaxis_title='Month',
        yaxis_title='Score (0-4)',
        yaxis_range=[0, 4],
        hovermode='x unified'
    )

    plot_json = json.dumps(fig, cls=PlotlyJSONEncoder)

    return render_template('trends.html', plot_json=plot_json, metrics=metrics)

@app.route('/unauthorized')
def unauthorized():
    """Show unauthorized access page"""
    return render_template('unauthorized.html')

# ========================================
# PE ADMIN ROUTES - User Management
# ========================================

@app.route('/admin/users')
@require_pe_admin
def admin_users():
    """PE Admin view - manage all users across all companies"""
    db = get_db()
    cursor = db.cursor()

    # Get filter and sort parameters
    company_filter = request.args.get('company', '')
    role_filter = request.args.get('role', '')
    status_filter = request.args.get('status', '')
    sort_by = request.args.get('sort', 'created_at')
    sort_order = request.args.get('order', 'desc')

    # Validate sort column to prevent SQL injection
    valid_sort_columns = {
        'name': 'u.first_name',
        'email': 'u.email',
        'company': 'c.name',
        'system_role': 'u.system_role',
        'assessment_role': 'u.role',
        'status': 'u.status',
        'created_at': 'u.created_at',
        'last_login': 'u.last_login_at'
    }

    sort_column = valid_sort_columns.get(sort_by, 'u.created_at')
    sort_direction = 'ASC' if sort_order == 'asc' else 'DESC'

    # Build query
    query = '''
        SELECT u.id, u.first_name, u.last_name, u.email, c.name as company_name,
               u.system_role, u.role as assessment_role, u.status, u.created_at,
               u.last_login_at, c.id as company_id
        FROM users u
        JOIN companies c ON u.company_id = c.id
        WHERE 1=1
    '''
    params = []

    if company_filter:
        query += ' AND c.id = ?'
        params.append(company_filter)

    if role_filter:
        query += ' AND u.system_role = ?'
        params.append(role_filter)

    if status_filter:
        query += ' AND u.status = ?'
        params.append(status_filter)

    # Add secondary sort by name for consistent ordering
    if sort_column != 'u.first_name':
        query += f' ORDER BY {sort_column} {sort_direction}, u.first_name ASC'
    else:
        query += f' ORDER BY {sort_column} {sort_direction}'

    cursor.execute(query, params)
    users = cursor.fetchall()

    # Get all companies for filter dropdown
    cursor.execute('SELECT id, name FROM companies ORDER BY name')
    companies = cursor.fetchall()

    # Get user statistics
    cursor.execute('SELECT COUNT(*) FROM users')
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE status = 'active'")
    active_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE system_role = 'pe_admin'")
    pe_admins = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE system_role = 'company_admin'")
    company_admins = cursor.fetchone()[0]

    db.close()

    stats = {
        'total': total_users,
        'active': active_users,
        'pe_admins': pe_admins,
        'company_admins': company_admins
    }

    return render_template('admin/users.html',
                         users=users,
                         companies=companies,
                         stats=stats,
                         filters={'company': company_filter, 'role': role_filter, 'status': status_filter},
                         sort_by=sort_by,
                         sort_order=sort_order)

@app.route('/admin/users/invite', methods=['GET', 'POST'])
@require_pe_admin
def admin_invite_user():
    """PE Admin - invite user (Company Admin, PE Admin, or regular user)"""
    if request.method == 'POST':
        email = request.form.get('email', '').lower().strip()
        company_id = request.form.get('company_id')
        system_role = request.form.get('system_role')
        assessment_role = request.form.get('assessment_role', 'builder')

        db = get_db()
        cursor = db.cursor()

        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            db.close()
            flash('User with this email already exists', 'error')
            return redirect(url_for('admin_invite_user'))

        # Check if pending invitation exists
        cursor.execute("""
            SELECT id FROM invitations
            WHERE email = ? AND status = 'pending' AND expires_at > CURRENT_TIMESTAMP
        """, (email,))
        if cursor.fetchone():
            db.close()
            flash('A pending invitation already exists for this email', 'warning')
            return redirect(url_for('admin_invite_user'))

        # Get company name
        cursor.execute("SELECT name FROM companies WHERE id = ?", (company_id,))
        company = cursor.fetchone()
        company_name = company[0] if company else 'Unknown'

        # Generate token
        token = generate_invitation_token()
        expires_at = datetime.now() + timedelta(days=7)

        # Create invitation
        cursor.execute("""
            INSERT INTO invitations
            (email, token, invited_by_user_id, company_id, system_role, assessment_role, status, expires_at)
            VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)
        """, (email, token, session['user_id'], company_id, system_role, assessment_role, expires_at))
        db.commit()
        db.close()

        # Send email
        inviter_name = session.get('first_name', 'Admin')
        invite_url = send_invitation_email(email, token, inviter_name, company_name)

        flash(f'Invitation sent to {email}', 'success')
        return redirect(url_for('admin_users'))

    # GET - show invitation form
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, name FROM companies ORDER BY name")
    companies = cursor.fetchall()
    db.close()

    return render_template('admin/invite_user.html', companies=companies)

@app.route('/admin/users/<int:user_id>/disable', methods=['POST'])
@require_pe_admin
def admin_disable_user(user_id):
    """PE Admin - disable a user"""
    db = get_db()
    cursor = db.cursor()

    # Prevent disabling self
    if user_id == session['user_id']:
        db.close()
        flash('You cannot disable your own account', 'error')
        return redirect(url_for('admin_users'))

    cursor.execute("UPDATE users SET status = 'disabled' WHERE id = ?", (user_id,))
    db.commit()
    db.close()

    flash('User has been disabled', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/users/<int:user_id>/enable', methods=['POST'])
@require_pe_admin
def admin_enable_user(user_id):
    """PE Admin - enable a user"""
    db = get_db()
    cursor = db.cursor()

    cursor.execute("UPDATE users SET status = 'active' WHERE id = ?", (user_id,))
    db.commit()
    db.close()

    flash('User has been enabled', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/users/<int:user_id>/delete', methods=['POST'])
@require_pe_admin
def admin_delete_user(user_id):
    """PE Admin - delete a user (use with caution)"""
    db = get_db()
    cursor = db.cursor()

    # Prevent deleting self
    if user_id == session['user_id']:
        db.close()
        flash('You cannot delete your own account', 'error')
        return redirect(url_for('admin_users'))

    # Get user info for confirmation
    cursor.execute("SELECT email FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()

    if user:
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        db.commit()
        flash(f'User {user[0]} has been deleted', 'warning')
    else:
        flash('User not found', 'error')

    db.close()
    return redirect(url_for('admin_users'))

# ========================================
# COMPANY ADMIN ROUTES - User Management
# ========================================

@app.route('/company/users')
@require_company_admin_or_pe_admin
def company_users():
    """Company Admin view - manage users in my company"""
    db = get_db()
    cursor = db.cursor()

    # Get filter parameters
    role_filter = request.args.get('role', '')
    status_filter = request.args.get('status', '')

    # Build query - only show users from same company
    query = '''
        SELECT u.id, u.first_name, u.last_name, u.email, c.name as company_name,
               u.system_role, u.role as assessment_role, u.status, u.created_at,
               u.last_login_at
        FROM users u
        JOIN companies c ON u.company_id = c.id
        WHERE u.company_id = ? AND u.system_role != 'pe_admin'
    '''
    params = [session['company_id']]

    if role_filter:
        query += ' AND u.system_role = ?'
        params.append(role_filter)

    if status_filter:
        query += ' AND u.status = ?'
        params.append(status_filter)

    query += ' ORDER BY u.created_at DESC'

    cursor.execute(query, params)
    users = cursor.fetchall()

    # Get company info
    cursor.execute('SELECT name FROM companies WHERE id = ?', (session['company_id'],))
    company = cursor.fetchone()

    # Get user statistics for this company
    cursor.execute('SELECT COUNT(*) FROM users WHERE company_id = ?', (session['company_id'],))
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE company_id = ? AND status = 'active'", (session['company_id'],))
    active_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE company_id = ? AND system_role = 'company_admin'", (session['company_id'],))
    company_admins = cursor.fetchone()[0]

    db.close()

    stats = {
        'total': total_users,
        'active': active_users,
        'company_admins': company_admins
    }

    return render_template('company/users.html',
                         users=users,
                         company=company,
                         stats=stats,
                         filters={'role': role_filter, 'status': status_filter})

@app.route('/company/users/invite', methods=['GET', 'POST'])
@require_company_admin_or_pe_admin
def company_invite_user():
    """Company Admin - invite user to my company"""
    if request.method == 'POST':
        email = request.form.get('email', '').lower().strip()
        assessment_role = request.form.get('assessment_role', 'builder')
        system_role = request.form.get('system_role', 'user')

        # Company admins can only create regular users or other company admins
        if session.get('system_role') == 'company_admin' and system_role == 'pe_admin':
            flash('You do not have permission to invite PE Admins', 'error')
            return redirect(url_for('company_invite_user'))

        db = get_db()
        cursor = db.cursor()

        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            db.close()
            flash('User with this email already exists', 'error')
            return redirect(url_for('company_invite_user'))

        # Check if pending invitation exists
        cursor.execute("""
            SELECT id FROM invitations
            WHERE email = ? AND status = 'pending' AND expires_at > CURRENT_TIMESTAMP
        """, (email,))
        if cursor.fetchone():
            db.close()
            flash('A pending invitation already exists for this email', 'warning')
            return redirect(url_for('company_invite_user'))

        # Get company name
        cursor.execute("SELECT name FROM companies WHERE id = ?", (session['company_id'],))
        company = cursor.fetchone()
        company_name = company[0] if company else 'Unknown'

        # Generate token
        token = generate_invitation_token()
        expires_at = datetime.now() + timedelta(days=7)

        # Create invitation
        cursor.execute("""
            INSERT INTO invitations
            (email, token, invited_by_user_id, company_id, system_role, assessment_role, status, expires_at)
            VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)
        """, (email, token, session['user_id'], session['company_id'], system_role, assessment_role, expires_at))
        db.commit()
        db.close()

        # Send email
        inviter_name = session.get('first_name', 'Admin')
        invite_url = send_invitation_email(email, token, inviter_name, company_name)

        flash(f'Invitation sent to {email}', 'success')
        return redirect(url_for('company_users'))

    # GET - show invitation form
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT name FROM companies WHERE id = ?", (session['company_id'],))
    company = cursor.fetchone()
    db.close()

    return render_template('company/invite_user.html', company=company)

@app.route('/company/users/<int:user_id>/disable', methods=['POST'])
@require_company_admin_or_pe_admin
def company_disable_user(user_id):
    """Company Admin - disable a user in my company"""
    db = get_db()
    cursor = db.cursor()

    # Verify user belongs to same company
    cursor.execute("SELECT company_id, system_role FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()

    if not user:
        db.close()
        flash('User not found', 'error')
        return redirect(url_for('company_users'))

    if user[0] != session['company_id']:
        db.close()
        flash('You can only manage users in your own company', 'error')
        return redirect(url_for('company_users'))

    # Prevent disabling PE Admins
    if user[1] == 'pe_admin' and session.get('system_role') != 'pe_admin':
        db.close()
        flash('You cannot disable PE Admins', 'error')
        return redirect(url_for('company_users'))

    # Prevent disabling self
    if user_id == session['user_id']:
        db.close()
        flash('You cannot disable your own account', 'error')
        return redirect(url_for('company_users'))

    cursor.execute("UPDATE users SET status = 'disabled' WHERE id = ?", (user_id,))
    db.commit()
    db.close()

    flash('User has been disabled', 'success')
    return redirect(url_for('company_users'))

@app.route('/company/users/<int:user_id>/enable', methods=['POST'])
@require_company_admin_or_pe_admin
def company_enable_user(user_id):
    """Company Admin - enable a user in my company"""
    db = get_db()
    cursor = db.cursor()

    # Verify user belongs to same company
    cursor.execute("SELECT company_id FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()

    if not user or user[0] != session['company_id']:
        db.close()
        flash('You can only manage users in your own company', 'error')
        return redirect(url_for('company_users'))

    cursor.execute("UPDATE users SET status = 'active' WHERE id = ?", (user_id,))
    db.commit()
    db.close()

    flash('User has been enabled', 'success')
    return redirect(url_for('company_users'))

# ========================================
# INVITATION ROUTES
# ========================================

@app.route('/invitations')
@require_company_admin_or_pe_admin
def view_invitations():
    """View pending invitations I've sent"""
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT i.id, i.email, i.system_role, i.assessment_role, i.status,
               i.created_at, i.expires_at, c.name as company_name
        FROM invitations i
        JOIN companies c ON i.company_id = c.id
        WHERE i.invited_by_user_id = ?
        ORDER BY i.created_at DESC
    """, (session['user_id'],))

    invitations = cursor.fetchall()
    db.close()

    return render_template('invitations.html', invitations=invitations)

@app.route('/invite/accept/<token>', methods=['GET', 'POST'])
def accept_invitation(token):
    """Accept an invitation (public, no login required)"""
    db = get_db()
    cursor = db.cursor()

    # Find invitation
    cursor.execute("""
        SELECT i.id, i.email, i.company_id, i.system_role, i.assessment_role,
               i.status, i.expires_at, c.name as company_name
        FROM invitations i
        JOIN companies c ON i.company_id = c.id
        WHERE i.token = ?
    """, (token,))
    invitation = cursor.fetchone()

    if not invitation:
        db.close()
        flash('Invalid invitation link', 'error')
        return redirect(url_for('login'))

    inv_id, inv_email, inv_company_id, inv_system_role, inv_assessment_role, inv_status, inv_expires_at, inv_company_name = invitation

    if inv_status != 'pending':
        db.close()
        flash('This invitation has already been used', 'error')
        return redirect(url_for('login'))

    # Check expiration
    expires_at = datetime.fromisoformat(inv_expires_at)
    if expires_at < datetime.now():
        cursor.execute("UPDATE invitations SET status = 'expired' WHERE token = ?", (token,))
        db.commit()
        db.close()
        flash('This invitation has expired', 'error')
        return redirect(url_for('login'))

    if request.method == 'POST':
        # Create user account
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        password = request.form.get('password')
        password_confirm = request.form.get('password_confirm')

        # Validation
        if not first_name or not last_name:
            flash('First name and last name are required', 'error')
            return render_template('accept_invitation.html', invitation={
                'email': inv_email,
                'company_name': inv_company_name,
                'system_role': inv_system_role,
                'assessment_role': inv_assessment_role
            }, token=token)

        if not password or len(password) < 8:
            flash('Password must be at least 8 characters', 'error')
            return render_template('accept_invitation.html', invitation={
                'email': inv_email,
                'company_name': inv_company_name,
                'system_role': inv_system_role,
                'assessment_role': inv_assessment_role
            }, token=token)

        if password != password_confirm:
            flash('Passwords do not match', 'error')
            return render_template('accept_invitation.html', invitation={
                'email': inv_email,
                'company_name': inv_company_name,
                'system_role': inv_system_role,
                'assessment_role': inv_assessment_role
            }, token=token)

        password_hash = generate_password_hash(password)

        # Create user
        cursor.execute("""
            INSERT INTO users
            (email, password_hash, first_name, last_name, role, company_id, system_role, status, invited_by, invited_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'active', ?, CURRENT_TIMESTAMP)
        """, (inv_email, password_hash, first_name, last_name, inv_assessment_role, inv_company_id, inv_system_role, session.get('user_id')))

        # Mark invitation as accepted
        cursor.execute("""
            UPDATE invitations
            SET status = 'accepted', accepted_at = CURRENT_TIMESTAMP
            WHERE token = ?
        """, (token,))

        db.commit()
        db.close()

        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))

    # GET - show signup form
    db.close()
    return render_template('accept_invitation.html', invitation={
        'email': inv_email,
        'company_name': inv_company_name,
        'system_role': inv_system_role,
        'assessment_role': inv_assessment_role
    }, token=token)

@app.route('/admin/companies')
def admin_companies():
    """PE Admin view - see all portfolio companies"""
    if 'user_id' not in session or not session.get('is_pe_admin'):
        flash('Access denied', 'error')
        return redirect(url_for('dashboard'))

    db = get_db()
    cursor = db.cursor()

    # PE admins with system_role='pe_admin' see ALL companies
    # Regular users only see their own company
    if session.get('system_role') == 'pe_admin':
        # PE Admin: Show ALL portfolio companies
        cursor.execute('''
            SELECT c.id, c.name, c.domain,
                   o.overall_oars, o.assessment_month
            FROM companies c
            LEFT JOIN oars_scores o ON c.id = o.company_id
            WHERE o.assessment_month = (
                SELECT MAX(assessment_month)
                FROM oars_scores
                WHERE company_id = c.id
            ) OR o.assessment_month IS NULL
            ORDER BY c.name
        ''')
    else:
        # Company admin or regular user - only see their own company
        cursor.execute('''
            SELECT c.id, c.name, c.domain,
                   o.overall_oars, o.assessment_month
            FROM companies c
            LEFT JOIN oars_scores o ON c.id = o.company_id
            WHERE c.id = ? AND (o.assessment_month = (
                SELECT MAX(assessment_month)
                FROM oars_scores
                WHERE company_id = c.id
            ) OR o.assessment_month IS NULL)
            ORDER BY c.name
        ''', (session['company_id'],))

    companies = cursor.fetchall()

    # Group companies by parent domain for PE admins
    grouped_companies = {}
    is_pe_admin = session.get('system_role') == 'pe_admin'

    for company in companies:
        domain = company[2]
        if is_pe_admin:
            parent = get_parent_domain(domain)
            if parent not in grouped_companies:
                grouped_companies[parent] = []
            grouped_companies[parent].append(company)
        else:
            grouped_companies[domain] = [company]

    db.close()

    return render_template('admin_companies.html',
                         companies=companies,
                         grouped_companies=grouped_companies,
                         is_cterminal_admin=is_pe_admin)

@app.route('/admin/company/<int:company_id>')
def admin_company_detail(company_id):
    """PE Admin view - detailed company report"""
    if 'user_id' not in session or not session.get('is_pe_admin'):
        flash('Access denied', 'error')
        return redirect(url_for('dashboard'))

    db = get_db()
    cursor = db.cursor()

    # Get company info
    cursor.execute('SELECT name, domain FROM companies WHERE id = ?', (company_id,))
    company = cursor.fetchone()

    if not company:
        flash('Company not found', 'error')
        return redirect(url_for('admin_companies'))

    # Get OARS history
    cursor.execute('''
        SELECT assessment_month, overall_oars, builder_avg, business_user_avg, manager_avg
        FROM oars_scores
        WHERE company_id = ?
        ORDER BY assessment_month ASC
    ''', (company_id,))

    oars_data = cursor.fetchall()

    # Get user count
    cursor.execute('SELECT COUNT(*) FROM users WHERE company_id = ?', (company_id,))
    user_count = cursor.fetchone()[0]

    db.close()

    # Create trend chart
    if oars_data:
        months = [row[0] for row in oars_data]
        overall = [row[1] for row in oars_data]
        builders = [row[2] for row in oars_data]
        business = [row[3] for row in oars_data]
        managers = [row[4] for row in oars_data]

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=months, y=overall, mode='lines+markers', name='Overall OARS'))
        fig.add_trace(go.Scatter(x=months, y=builders, mode='lines+markers', name='Builders'))
        fig.add_trace(go.Scatter(x=months, y=business, mode='lines+markers', name='Business Users'))
        fig.add_trace(go.Scatter(x=months, y=managers, mode='lines+markers', name='Managers'))

        fig.update_layout(
            title=f'{company[0]} - AI Readiness Scores Over Time',
            xaxis_title='Month',
            yaxis_title='Score (0-4)',
            yaxis_range=[0, 4]
        )

        plot_json = json.dumps(fig, cls=PlotlyJSONEncoder)
    else:
        plot_json = None

    return render_template('admin_company_detail.html',
                         company=company,
                         user_count=user_count,
                         oars_data=oars_data,
                         plot_json=plot_json)

if __name__ == '__main__':
    # Initialize database if it doesn't exist
    if not os.path.exists(DATABASE):
        init_db()

    app.run(debug=True, host='0.0.0.0', port=8080)

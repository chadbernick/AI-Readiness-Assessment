"""
Create sample data for testing the AI Readiness Assessment tool
"""

import sqlite3
import json
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
import random

DATABASE = 'ai_readiness.db'

def create_sample_data():
    """Create sample companies, users, and assessments"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    # Sample companies
    companies = [
        ('acme.com', 'Acme Corp'),
        ('techstartup.io', 'Tech Startup'),
        ('enterprise.com', 'Enterprise Inc'),
    ]

    company_ids = {}
    for domain, name in companies:
        cursor.execute('INSERT OR IGNORE INTO companies (domain, name) VALUES (?, ?)',
                      (domain, name))
        cursor.execute('SELECT id FROM companies WHERE domain = ?', (domain,))
        company_ids[domain] = cursor.fetchone()[0]

    # Sample users
    users = [
        # Acme Corp
        ('john.builder@acme.com', 'John', 'Doe', 'builder', 'acme.com', False),
        ('jane.analyst@acme.com', 'Jane', 'Smith', 'business_user', 'acme.com', False),
        ('bob.manager@acme.com', 'Bob', 'Johnson', 'manager', 'acme.com', False),
        # Tech Startup
        ('alice.eng@techstartup.io', 'Alice', 'Chen', 'builder', 'techstartup.io', False),
        ('carlos.ops@techstartup.io', 'Carlos', 'Rodriguez', 'business_user', 'techstartup.io', False),
        ('diana.lead@techstartup.io', 'Diana', 'Kim', 'manager', 'techstartup.io', False),
        # PE Admin
        ('admin@pe-firm.com', 'Admin', 'User', 'admin', 'pe-firm.com', True),
    ]

    password_hash = generate_password_hash('password123')

    for email, first, last, role, domain, is_admin in users:
        company_id = company_ids[domain]
        cursor.execute('''
            INSERT OR IGNORE INTO users (email, password_hash, first_name, last_name, role, company_id, is_pe_admin)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (email, password_hash, first, last, role, company_id, is_admin))

    db.commit()

    # Create sample assessments for the past 6 months
    from rubric_config import get_rubric, calculate_weighted_average, DIMENSION_WEIGHTS

    # Get user IDs
    cursor.execute('SELECT id, role, company_id FROM users WHERE email NOT LIKE "%pe-firm.com"')
    users_data = cursor.fetchall()

    # Generate assessments for last 6 months
    for month_offset in range(6, 0, -1):
        assessment_date = datetime.now() - timedelta(days=30 * month_offset)
        assessment_month = assessment_date.strftime('%Y-%m')

        for user_id, role, company_id in users_data:
            if role == 'admin':
                continue

            # Create assessment
            cursor.execute('''
                INSERT INTO assessments (user_id, company_id, role_type, assessment_month, submitted_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, company_id, role, assessment_month, assessment_date))

            assessment_id = cursor.lastrowid

            # Get rubric for this role
            rubric = get_rubric(role)

            # Generate random but realistic scores (improving over time)
            base_score = 1.5 + (6 - month_offset) * 0.3  # Gradual improvement
            category_scores = {}

            for category, config in rubric.items():
                # Random variation around base score
                score = min(4, max(0, int(base_score + random.uniform(-0.5, 0.8))))
                weight = config['weight']

                # Create some sample evidence
                evidence_texts = [
                    f"Completed training on {category}",
                    f"Implemented improvements in {category}",
                    f"Documented best practices for {category}",
                    f"Peer review completed for {category}",
                ]
                evidence_text = random.choice(evidence_texts)

                cursor.execute('''
                    INSERT INTO category_scores
                    (assessment_id, category_name, score, weight, evidence_text, evidence_links)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (assessment_id, category, score, weight, evidence_text, '[]'))

                category_scores[category] = score

            db.commit()

        # Compute OARS for this month
        cursor.execute('SELECT DISTINCT company_id FROM assessments WHERE assessment_month = ?',
                      (assessment_month,))
        for (comp_id,) in cursor.fetchall():
            recompute_oars_for_month(comp_id, assessment_month, cursor, db)

    db.commit()
    db.close()

    print("Sample data created successfully!")
    print("\nSample login credentials:")
    print("  Email: john.builder@acme.com")
    print("  Password: password123")
    print("\n  Email: admin@pe-firm.com (PE Admin)")
    print("  Password: password123")
    print("\nAll users have the same password: password123")

def recompute_oars_for_month(company_id, assessment_month, cursor, db):
    """Recompute OARS for a specific company and month"""
    from rubric_config import get_rubric, calculate_weighted_average, DIMENSION_WEIGHTS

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

if __name__ == '__main__':
    create_sample_data()

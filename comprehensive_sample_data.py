"""
Comprehensive Sample Data Generator
Creates 6 months of assessment data for CTerminal portfolio companies
"""

import sqlite3
import json
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
import random

DATABASE = 'ai_readiness.db'

def apply_schema_updates():
    """Apply V2 schema updates"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    # Check if theme column exists
    cursor.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cursor.fetchall()]

    if 'theme' not in columns:
        print("Adding theme column to users table...")
        cursor.execute("ALTER TABLE users ADD COLUMN theme TEXT DEFAULT 'dark' CHECK(theme IN ('light', 'dark'))")
        cursor.execute("UPDATE users SET theme = 'dark' WHERE theme IS NULL")
        db.commit()
        print("✓ Schema updated")
    else:
        print("✓ Schema already up to date")

    db.close()

def create_comprehensive_data():
    """Create comprehensive test data with 6 months of history"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    # CTerminal companies and subdomains
    companies = [
        ('cterminal.com', 'CTerminal Partners'),
        ('acmecorp.cterminal.com', 'Acme Corporation'),
        ('techstartup.cterminal.com', 'Tech Startup Inc'),
        ('manufacturing.cterminal.com', 'Manufacturing Co'),
        ('fintech.cterminal.com', 'FinTech Solutions'),
        ('healthcare.cterminal.com', 'Healthcare Systems'),
    ]

    company_ids = {}
    for domain, name in companies:
        cursor.execute('INSERT OR IGNORE INTO companies (domain, name) VALUES (?, ?)',
                      (domain, name))
        cursor.execute('SELECT id FROM companies WHERE domain = ?', (domain,))
        company_ids[domain] = cursor.fetchone()[0]

    # Create users for each company (multiple per company for realistic data)
    users_data = [
        # CTerminal PE admins
        ('sarah.admin@cterminal.com', 'Sarah', 'Chen', 'admin', 'cterminal.com', 'dark'),
        ('michael.pe@cterminal.com', 'Michael', 'Rodriguez', 'manager', 'cterminal.com', 'dark'),

        # Acme Corporation (5 users)
        ('john.builder@acmecorp.cterminal.com', 'John', 'Doe', 'builder', 'acmecorp.cterminal.com', 'dark'),
        ('jane.analyst@acmecorp.cterminal.com', 'Jane', 'Smith', 'business_user', 'acmecorp.cterminal.com', 'light'),
        ('bob.manager@acmecorp.cterminal.com', 'Bob', 'Johnson', 'manager', 'acmecorp.cterminal.com', 'dark'),
        ('emily.builder@acmecorp.cterminal.com', 'Emily', 'Davis', 'builder', 'acmecorp.cterminal.com', 'dark'),
        ('chris.ops@acmecorp.cterminal.com', 'Chris', 'Wilson', 'business_user', 'acmecorp.cterminal.com', 'dark'),

        # Tech Startup (5 users)
        ('alice.eng@techstartup.cterminal.com', 'Alice', 'Johnson', 'builder', 'techstartup.cterminal.com', 'dark'),
        ('david.ops@techstartup.cterminal.com', 'David', 'Lee', 'business_user', 'techstartup.cterminal.com', 'light'),
        ('emma.lead@techstartup.cterminal.com', 'Emma', 'Martinez', 'manager', 'techstartup.cterminal.com', 'dark'),
        ('frank.builder@techstartup.cterminal.com', 'Frank', 'Anderson', 'builder', 'techstartup.cterminal.com', 'dark'),
        ('grace.analyst@techstartup.cterminal.com', 'Grace', 'Taylor', 'business_user', 'techstartup.cterminal.com', 'dark'),

        # Manufacturing (5 users)
        ('carlos.manager@manufacturing.cterminal.com', 'Carlos', 'Garcia', 'manager', 'manufacturing.cterminal.com', 'dark'),
        ('diana.builder@manufacturing.cterminal.com', 'Diana', 'Lee', 'builder', 'manufacturing.cterminal.com', 'light'),
        ('ethan.ops@manufacturing.cterminal.com', 'Ethan', 'Brown', 'business_user', 'manufacturing.cterminal.com', 'dark'),
        ('fiona.builder@manufacturing.cterminal.com', 'Fiona', 'White', 'builder', 'manufacturing.cterminal.com', 'dark'),
        ('george.analyst@manufacturing.cterminal.com', 'George', 'Miller', 'business_user', 'manufacturing.cterminal.com', 'dark'),

        # FinTech (4 users)
        ('henry.cto@fintech.cterminal.com', 'Henry', 'Davis', 'manager', 'fintech.cterminal.com', 'dark'),
        ('iris.eng@fintech.cterminal.com', 'Iris', 'Thomas', 'builder', 'fintech.cterminal.com', 'dark'),
        ('jack.builder@fintech.cterminal.com', 'Jack', 'Moore', 'builder', 'fintech.cterminal.com', 'light'),
        ('kate.analyst@fintech.cterminal.com', 'Kate', 'Jackson', 'business_user', 'fintech.cterminal.com', 'dark'),

        # Healthcare (4 users)
        ('laura.vp@healthcare.cterminal.com', 'Laura', 'Martin', 'manager', 'healthcare.cterminal.com', 'dark'),
        ('mark.builder@healthcare.cterminal.com', 'Mark', 'Garcia', 'builder', 'healthcare.cterminal.com', 'dark'),
        ('nina.ops@healthcare.cterminal.com', 'Nina', 'Lopez', 'business_user', 'healthcare.cterminal.com', 'dark'),
        ('oscar.eng@healthcare.cterminal.com', 'Oscar', 'Wilson', 'builder', 'healthcare.cterminal.com', 'light'),
    ]

    password_hash = generate_password_hash('password123')
    user_ids = {}

    for email, first, last, role, domain, theme in users_data:
        company_id = company_ids[domain]
        cursor.execute('''
            INSERT OR IGNORE INTO users (email, password_hash, first_name, last_name, role, company_id, is_pe_admin, theme)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (email, password_hash, first, last, role, company_id, False, theme))

        cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
        user_ids[email] = cursor.fetchone()[0]

    db.commit()

    # Generate 6 months of assessment data
    from rubric_config import get_rubric, calculate_weighted_average, DIMENSION_WEIGHTS

    # Starting 6 months ago
    start_date = datetime.now() - timedelta(days=180)

    print("\nGenerating 6 months of assessment data...")

    for month_offset in range(6):
        assessment_date = start_date + timedelta(days=30 * month_offset)
        assessment_month = assessment_date.strftime('%Y-%m')

        print(f"\nMonth: {assessment_month}")

        # Generate assessments for each user
        for email, first, last, role, domain, theme in users_data:
            # Skip PE admins
            if domain == 'cterminal.com':
                continue

            user_id = user_ids[email]
            company_id = company_ids[domain]

            # Create assessment
            cursor.execute('''
                INSERT INTO assessments (user_id, company_id, role_type, assessment_month, submitted_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, company_id, role, assessment_month, assessment_date))

            assessment_id = cursor.lastrowid

            # Get rubric for this role
            rubric = get_rubric(role)

            # Generate scores with improvement over time
            base_score = 1.5 + (month_offset * 0.35)  # Gradual improvement

            # Add company-specific variation
            company_multipliers = {
                'acmecorp.cterminal.com': 1.0,  # Average
                'techstartup.cterminal.com': 1.2,  # Higher performing
                'manufacturing.cterminal.com': 0.9,  # Lower but improving
                'fintech.cterminal.com': 1.15,  # High performers
                'healthcare.cterminal.com': 0.95,  # Cautious, steady
            }

            multiplier = company_multipliers.get(domain, 1.0)
            base_score = base_score * multiplier

            category_scores = {}

            for category, config in rubric.items():
                # Random variation around base score
                score = min(4, max(0, int(base_score + random.uniform(-0.6, 0.9))))
                weight = config['weight']

                # Create evidence
                evidence_texts = [
                    f"Completed training and implementation for {category}",
                    f"Established best practices in {category}",
                    f"Demonstrated proficiency in {category}",
                    f"Led initiatives in {category}",
                    f"Achieved measurable improvements in {category}",
                ]
                evidence_text = random.choice(evidence_texts)

                cursor.execute('''
                    INSERT INTO category_scores
                    (assessment_id, category_name, score, weight, evidence_text, evidence_links)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (assessment_id, category, score, weight, evidence_text, '[]'))

                category_scores[category] = score

        db.commit()

        # Compute OARS for all companies for this month
        for domain, company_id in company_ids.items():
            if domain == 'cterminal.com':
                continue
            recompute_oars_for_month(company_id, assessment_month, cursor, db)

        print(f"✓ Generated assessments for {len([u for u in users_data if u[4] != 'cterminal.com'])} users")

    db.commit()
    db.close()

    print("\n" + "="*60)
    print("✅ COMPREHENSIVE SAMPLE DATA CREATED SUCCESSFULLY!")
    print("="*60)
    print("\n📊 Summary:")
    print(f"  • Companies: {len(companies)}")
    print(f"  • Users: {len(users_data)}")
    print(f"  • Months of data: 6")
    print(f"  • Total assessments: ~{len([u for u in users_data if u[4] != 'cterminal.com']) * 6}")
    print("\n🔑 Login Credentials (all passwords: password123):")
    print("\n  CTerminal PE Admins:")
    print("    • sarah.admin@cterminal.com")
    print("    • michael.pe@cterminal.com")
    print("\n  Portfolio Companies:")
    print("    • Acme Corp: john.builder@acmecorp.cterminal.com")
    print("    • Tech Startup: alice.eng@techstartup.cterminal.com")
    print("    • Manufacturing: carlos.manager@manufacturing.cterminal.com")
    print("    • FinTech: henry.cto@fintech.cterminal.com")
    print("    • Healthcare: laura.vp@healthcare.cterminal.com")
    print("\n💡 Features to test:")
    print("  ✓ Dark mode UI (default)")
    print("  ✓ Light/Dark theme toggle in Profile")
    print("  ✓ 6 months of trend data")
    print("  ✓ Subdomain grouping in PE admin view")
    print("  ✓ Wizard assessments")
    print("  ✓ OARS score calculations")
    print("\n🚀 Start app: python app.py")
    print("🌐 Access: http://localhost:5000")
    print("="*60)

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

    db.commit()

if __name__ == '__main__':
    print("="*60)
    print("AI Readiness Assessment - Comprehensive Sample Data")
    print("="*60)
    print("\nThis will create:")
    print("  • 6 portfolio companies (cterminal.com subdomains)")
    print("  • 28 users across companies")
    print("  • 6 months of historical assessment data")
    print("  • Dark mode UI theme enabled by default")
    print("\n⚠️  This will update your database schema and add data.")
    print("\nPress Enter to continue or Ctrl+C to cancel...")
    input()

    apply_schema_updates()
    create_comprehensive_data()

#!/usr/bin/env python3
"""
Generate 15 Mock Companies with Assessment Data
Creates realistic portfolio for PE firm demonstration
"""

import sqlite3
import random
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from rubric_config import get_rubric, calculate_weighted_average, DIMENSION_WEIGHTS

DATABASE = 'ai_readiness.db'

# Company definitions: (domain, name, industry, maturity_level, size)
COMPANIES = [
    ('retailco.cterminal.com', 'RetailCo Inc', 'Retail', 'medium', 'medium'),
    ('healthtech.cterminal.com', 'HealthTech Solutions', 'Healthcare', 'high', 'large'),
    ('autoparts.cterminal.com', 'AutoParts Manufacturing', 'Manufacturing', 'low', 'medium'),
    ('finserve.cterminal.com', 'Financial Services Group', 'Finance', 'high', 'large'),
    ('cloudops.cterminal.com', 'CloudOps Technologies', 'Technology', 'high', 'large'),
    ('pharmaco.cterminal.com', 'PharmaCo Research', 'Healthcare', 'medium', 'medium'),
    ('steelworks.cterminal.com', 'SteelWorks Industries', 'Manufacturing', 'low', 'large'),
    ('investbank.cterminal.com', 'InvestBank Capital', 'Finance', 'medium', 'medium'),
    ('fastship.cterminal.com', 'FastShip Logistics', 'Logistics', 'medium', 'medium'),
    ('energyplus.cterminal.com', 'EnergyPlus Corp', 'Energy', 'low', 'large'),
    ('mediahub.cterminal.com', 'MediaHub Productions', 'Media', 'medium', 'small'),
    ('consultpro.cterminal.com', 'ConsultPro Services', 'Professional Services', 'high', 'medium'),
    ('innovatesoft.cterminal.com', 'InnovateSoft Inc', 'Technology', 'high', 'medium'),
    ('fashiontrends.cterminal.com', 'FashionTrends Retail', 'Retail', 'medium', 'small'),
    ('datasphere.cterminal.com', 'DataSphere Analytics', 'Technology', 'high', 'medium'),
]

# User counts by company size
USER_COUNTS = {
    'small': {'builder': 2, 'business_user': 2, 'manager': 1},   # 5 users
    'medium': {'builder': 3, 'business_user': 2, 'manager': 2},  # 7 users
    'large': {'builder': 3, 'business_user': 3, 'manager': 2},   # 8 users
}

# Company maturity multipliers
MATURITY_LEVELS = {
    'high': 1.2,      # Tech companies, fast movers
    'medium': 1.0,    # Average
    'low': 0.85       # Traditional industries, slower adoption
}

# Name pools
FIRST_NAMES = [
    'Alex', 'Sarah', 'Michael', 'Emily', 'David', 'Jessica', 'James', 'Jennifer',
    'Robert', 'Linda', 'John', 'Patricia', 'William', 'Maria', 'Richard', 'Susan',
    'Joseph', 'Karen', 'Thomas', 'Nancy', 'Christopher', 'Lisa', 'Daniel', 'Betty',
    'Matthew', 'Margaret', 'Anthony', 'Sandra', 'Mark', 'Ashley', 'Donald', 'Kimberly',
    'Paul', 'Donna', 'Steven', 'Michelle', 'Andrew', 'Carol', 'Joshua', 'Amanda',
    'Kevin', 'Melissa', 'Brian', 'Deborah', 'George', 'Stephanie', 'Edward', 'Rebecca',
    'Ronald', 'Sharon', 'Timothy', 'Cynthia', 'Jason', 'Kathleen', 'Jeffrey', 'Laura',
    'Ryan', 'Helen', 'Jacob', 'Amy', 'Gary', 'Shirley', 'Nicholas', 'Angela', 'Eric', 'Anna'
]

LAST_NAMES = [
    'Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis',
    'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson',
    'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin', 'Lee', 'Perez', 'Thompson',
    'White', 'Harris', 'Sanchez', 'Clark', 'Ramirez', 'Lewis', 'Robinson', 'Walker',
    'Young', 'Allen', 'King', 'Wright', 'Scott', 'Torres', 'Nguyen', 'Hill', 'Flores',
    'Green', 'Adams', 'Nelson', 'Baker', 'Hall', 'Rivera', 'Campbell', 'Mitchell',
    'Carter', 'Roberts', 'Gomez', 'Phillips', 'Evans', 'Turner', 'Diaz', 'Parker'
]

def create_companies():
    """Create all companies in database"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    company_ids = {}
    created_count = 0

    for domain, name, industry, maturity, size in COMPANIES:
        # Check if exists
        cursor.execute('SELECT id FROM companies WHERE domain = ?', (domain,))
        existing = cursor.fetchone()

        if existing:
            company_ids[domain] = existing[0]
            print(f"  ✓ {name} - already exists")
        else:
            cursor.execute(
                'INSERT INTO companies (domain, name) VALUES (?, ?)',
                (domain, name)
            )
            company_ids[domain] = cursor.lastrowid
            created_count += 1
            print(f"  + {name} ({industry})")

    db.commit()
    db.close()

    print(f"\n  Created {created_count} new companies")
    return company_ids

def create_users_for_company(company_id, domain, size, company_name):
    """Create users for a company"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    user_template = USER_COUNTS[size]
    password_hash = generate_password_hash('password123')

    used_names = set()
    users_created = []

    for role, count in user_template.items():
        for _ in range(count):
            # Generate unique name
            attempts = 0
            while attempts < 100:
                first = random.choice(FIRST_NAMES)
                last = random.choice(LAST_NAMES)
                name_key = f"{first}_{last}"

                if name_key not in used_names:
                    used_names.add(name_key)
                    break
                attempts += 1

            email = f"{first.lower()}.{last.lower()}@{domain}"

            # Check if user exists
            cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
            if cursor.fetchone():
                continue

            cursor.execute('''
                INSERT INTO users
                (email, password_hash, first_name, last_name, role, company_id,
                 system_role, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 'user', 'active', CURRENT_TIMESTAMP)
            ''', (email, password_hash, first, last, role, company_id))

            users_created.append({
                'id': cursor.lastrowid,
                'email': email,
                'role': role,
                'first_name': first,
                'last_name': last
            })

    db.commit()
    db.close()

    return users_created

def generate_assessments_for_user(user_id, company_id, role, company_maturity):
    """Generate 6 months of assessments for a user"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    # Get user-specific variance (consistent across months)
    user_variance = random.uniform(-0.3, 0.3)
    maturity_multiplier = MATURITY_LEVELS[company_maturity]

    assessments_created = 0

    for month_offset in range(6, 0, -1):  # 6 months ago to 1 month ago
        # Calculate assessment date
        assessment_date = datetime.now() - timedelta(days=30 * month_offset)
        assessment_month = assessment_date.strftime('%Y-%m')

        # Check if assessment exists
        cursor.execute('''
            SELECT id FROM assessments
            WHERE user_id = ? AND role_type = ? AND assessment_month = ?
        ''', (user_id, role, assessment_month))

        if cursor.fetchone():
            continue

        # Calculate base score with progression
        base_score = 1.5 + ((6 - month_offset) * 0.3)  # 1.5 → 3.3
        base_score = base_score * maturity_multiplier
        base_score = base_score + user_variance
        base_score = max(0.5, min(3.8, base_score))

        # Create assessment
        cursor.execute('''
            INSERT INTO assessments (user_id, company_id, role_type, assessment_month, submitted_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, company_id, role, assessment_month, assessment_date))

        assessment_id = cursor.lastrowid

        # Get rubric for this role
        rubric = get_rubric(role)

        # Generate category scores
        for category, config in rubric.items():
            # Generate score with category-specific variance
            score = base_score + random.uniform(-0.8, 0.8)
            score = int(round(max(0, min(4, score))))  # Clamp to L0-L4

            weight = config['weight']

            # Generate evidence
            evidence_templates = [
                f"Demonstrated proficiency in {category}",
                f"Implemented best practices for {category}",
                f"Led initiatives in {category}",
                f"Completed training and projects in {category}",
                f"Established standards for {category}",
                f"Achieved measurable improvements in {category}",
                f"Collaborated on {category} improvements"
            ]
            evidence = random.choice(evidence_templates)

            cursor.execute('''
                INSERT INTO category_scores
                (assessment_id, category_name, score, weight, evidence_text, evidence_links)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (assessment_id, category, score, weight, evidence, '[]'))

        assessments_created += 1

    db.commit()
    db.close()

    return assessments_created

def recompute_oars_for_month(company_id, assessment_month):
    """Recompute OARS for a specific company and month"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    # Get all scores for this company/month
    cursor.execute('''
        SELECT a.role_type, cs.category_name, cs.score, cs.weight
        FROM assessments a
        JOIN category_scores cs ON a.id = cs.assessment_id
        WHERE a.company_id = ? AND a.assessment_month = ?
    ''', (company_id, assessment_month))

    results = cursor.fetchall()

    if not results:
        db.close()
        return

    # Group by role
    role_scores = {'builder': {}, 'business_user': {}, 'manager': {}}
    for role_type, category, score, weight in results:
        if category not in role_scores[role_type]:
            role_scores[role_type][category] = []
        role_scores[role_type][category].append(score)

    # Calculate averages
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

    # Store OARS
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
    db.close()

def main():
    print("="*70)
    print("GENERATING 15 MOCK COMPANIES WITH ASSESSMENT DATA")
    print("="*70)

    # Step 1: Create companies
    print("\n[1/4] Creating companies...")
    company_ids = create_companies()

    # Step 2: Create users and assessments
    print("\n[2/4] Creating users and generating assessments...")
    total_users = 0
    total_assessments = 0
    companies_months = set()

    for domain, name, industry, maturity, size in COMPANIES:
        company_id = company_ids[domain]
        print(f"\n  {name}:")

        # Create users
        users = create_users_for_company(company_id, domain, size, name)
        total_users += len(users)
        print(f"    Users: {len(users)} ({size})")

        # Generate assessments for each user
        user_assessments = 0
        for user in users:
            assessments = generate_assessments_for_user(
                user['id'], company_id, user['role'], maturity
            )
            user_assessments += assessments

            # Track company/month combinations for OARS computation
            for month_offset in range(6, 0, -1):
                assessment_date = datetime.now() - timedelta(days=30 * month_offset)
                assessment_month = assessment_date.strftime('%Y-%m')
                companies_months.add((company_id, assessment_month))

        total_assessments += user_assessments
        print(f"    Assessments: {user_assessments} (6 months × {len(users)} users)")

    # Step 3: Compute OARS
    print("\n[3/4] Computing OARS scores...")
    oars_count = 0
    for company_id, month in sorted(companies_months):
        recompute_oars_for_month(company_id, month)
        oars_count += 1

    print(f"  ✓ Computed {oars_count} OARS scores")

    # Print statistics
    print("\n" + "="*70)
    print("✅ GENERATION COMPLETE")
    print("="*70)
    print(f"\nCompanies: {len(COMPANIES)}")
    print(f"Total Users: {total_users}")
    print(f"Assessments Generated: {total_assessments}")
    print(f"OARS Scores: {oars_count}")

    # Calculate date range
    start_date = datetime.now() - timedelta(days=180)
    end_date = datetime.now() - timedelta(days=30)
    print(f"Date Range: {start_date.strftime('%Y-%m')} to {end_date.strftime('%Y-%m')}")

    print("\n📊 Industry Breakdown:")
    industry_counts = {}
    for _, _, industry, _, _ in COMPANIES:
        industry_counts[industry] = industry_counts.get(industry, 0) + 1

    for industry, count in sorted(industry_counts.items()):
        print(f"  • {industry}: {count} companies")

    print("\n🔑 All users have password: password123")
    print("🌐 Access at: http://localhost:8080")
    print("="*70)

if __name__ == '__main__':
    main()

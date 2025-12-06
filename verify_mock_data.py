#!/usr/bin/env python3
"""
Verify Mock Company Data
Shows sample data and trends from the generated companies
"""

import sqlite3
from typing import List, Tuple

DATABASE = 'ai_readiness.db'


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "="*80)
    print(f" {title}")
    print("="*80)


def show_company_overview(conn: sqlite3.Connection):
    """Display overview of all companies with user counts."""
    print_section("COMPANY OVERVIEW")

    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            c.name,
            c.domain,
            COUNT(DISTINCT u.id) as user_count,
            COUNT(DISTINCT a.id) as assessment_count,
            COUNT(DISTINCT a.assessment_month) as months_with_data
        FROM companies c
        LEFT JOIN users u ON c.id = u.company_id AND u.is_pe_admin = 0
        LEFT JOIN assessments a ON c.id = a.company_id
        WHERE c.domain LIKE '%.cterminal.com'
        GROUP BY c.id, c.name, c.domain
        ORDER BY c.name
    """)

    companies = cursor.fetchall()

    print(f"\n{'Company':<35} {'Domain':<30} {'Users':<8} {'Assess.':<10} {'Months'}")
    print("-"*80)

    for name, domain, users, assessments, months in companies:
        domain_short = domain.replace('.cterminal.com', '')
        print(f"{name:<35} {domain_short:<30} {users:<8} {assessments:<10} {months}")

    print(f"\nTotal: {len(companies)} companies")


def show_sample_users(conn: sqlite3.Connection):
    """Display sample users from different companies."""
    print_section("SAMPLE USERS")

    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            c.name as company,
            u.first_name || ' ' || u.last_name as name,
            u.email,
            u.role
        FROM users u
        JOIN companies c ON u.company_id = c.id
        WHERE c.domain LIKE '%.cterminal.com'
        ORDER BY c.name, u.role, u.last_name
        LIMIT 20
    """)

    users = cursor.fetchall()

    print(f"\n{'Company':<30} {'Name':<25} {'Role':<15} {'Email':<45}")
    print("-"*80)

    for company, name, email, role in users:
        print(f"{company:<30} {name:<25} {role:<15} {email:<45}")


def show_oars_progression(conn: sqlite3.Connection):
    """Display OARS score progression for top companies."""
    print_section("OARS PROGRESSION (Sample Companies)")

    cursor = conn.cursor()

    # Get a few sample companies
    cursor.execute("""
        SELECT DISTINCT c.id, c.name
        FROM companies c
        JOIN oars_scores o ON c.id = o.company_id
        WHERE c.domain LIKE '%.cterminal.com'
        ORDER BY c.name
        LIMIT 5
    """)

    companies = cursor.fetchall()

    for company_id, company_name in companies:
        cursor.execute("""
            SELECT
                assessment_month,
                ROUND(overall_oars, 2) as oars,
                ROUND(builder_avg, 2) as builder,
                ROUND(business_user_avg, 2) as business,
                ROUND(manager_avg, 2) as manager
            FROM oars_scores
            WHERE company_id = ?
            ORDER BY assessment_month
        """, (company_id,))

        scores = cursor.fetchall()

        print(f"\n{company_name}")
        print(f"{'Month':<12} {'OARS':<8} {'Builder':<10} {'Business':<10} {'Manager'}")
        print("-"*60)

        for month, oars, builder, business, manager in scores:
            oars_str = f"{oars:.2f}" if oars else "N/A"
            builder_str = f"{builder:.2f}" if builder else "N/A"
            business_str = f"{business:.2f}" if business else "N/A"
            manager_str = f"{manager:.2f}" if manager else "N/A"
            print(f"{month:<12} {oars_str:<8} {builder_str:<10} {business_str:<10} {manager_str}")


def show_assessment_sample(conn: sqlite3.Connection):
    """Display sample assessment details."""
    print_section("SAMPLE ASSESSMENT DETAILS")

    cursor = conn.cursor()

    # Get one recent assessment
    cursor.execute("""
        SELECT
            c.name as company,
            u.first_name || ' ' || u.last_name as user_name,
            a.role_type,
            a.assessment_month
        FROM assessments a
        JOIN users u ON a.user_id = u.id
        JOIN companies c ON a.company_id = c.id
        WHERE c.domain LIKE '%.cterminal.com'
          AND a.assessment_month = '2025-11'
        ORDER BY RANDOM()
        LIMIT 1
    """)

    assessment = cursor.fetchone()

    if assessment:
        company, user_name, role_type, month = assessment

        print(f"\nCompany: {company}")
        print(f"User: {user_name}")
        print(f"Role: {role_type}")
        print(f"Month: {month}")

        # Get category scores for this assessment
        cursor.execute("""
            SELECT
                cs.category_name,
                cs.score,
                cs.weight
            FROM assessments a
            JOIN category_scores cs ON a.id = cs.assessment_id
            JOIN users u ON a.user_id = u.id
            JOIN companies c ON a.company_id = c.id
            WHERE c.name = ?
              AND u.first_name || ' ' || u.last_name = ?
              AND a.role_type = ?
              AND a.assessment_month = ?
            ORDER BY cs.category_name
        """, (company, user_name, role_type, month))

        scores = cursor.fetchall()

        print(f"\n{'Category':<40} {'Score':<8} {'Weight'}")
        print("-"*60)

        total_weighted = 0
        total_weight = 0

        for category, score, weight in scores:
            print(f"{category:<40} {score:<8} {weight:.2f}")
            total_weighted += score * weight
            total_weight += weight

        if total_weight > 0:
            weighted_avg = total_weighted / total_weight
            print("-"*60)
            print(f"{'Weighted Average:':<40} {weighted_avg:.2f}")


def show_industry_comparison(conn: sqlite3.Connection):
    """Show industry-based comparison."""
    print_section("INDUSTRY COMPARISON (Latest Month)")

    cursor = conn.cursor()

    # Map companies to industries (based on our generation script)
    industry_map = {
        'CloudOps Technologies': 'Technology',
        'DataStream Analytics': 'Technology',
        'AI Ventures Inc': 'Technology',
        'HealthTech Solutions': 'Healthcare',
        'Medical AI Systems': 'Healthcare',
        'AutoParts Manufacturing': 'Manufacturing',
        'Precision Manufacturing Co': 'Manufacturing',
        'Financial Services Group': 'Finance',
        'Wealth Advisors Inc': 'Finance',
        'RetailCo Inc': 'Retail',
        'ECommerce Plus': 'Retail',
        'Green Energy Solutions': 'Energy',
        'Global Logistics Partners': 'Logistics',
        'Digital Media Group': 'Media',
        'ConsultPro Services': 'Professional Services'
    }

    # Get latest OARS scores
    cursor.execute("""
        SELECT
            c.name,
            o.overall_oars
        FROM companies c
        JOIN oars_scores o ON c.id = o.company_id
        WHERE c.domain LIKE '%.cterminal.com'
          AND o.assessment_month = '2025-11'
        ORDER BY o.overall_oars DESC
    """)

    scores = cursor.fetchall()

    # Group by industry
    industry_scores = {}
    for name, oars in scores:
        industry = industry_map.get(name, 'Other')
        if industry not in industry_scores:
            industry_scores[industry] = []
        if oars:
            industry_scores[industry].append(oars)

    # Calculate averages
    print(f"\n{'Industry':<25} {'Avg OARS':<12} {'Companies':<12} {'Range'}")
    print("-"*70)

    for industry in sorted(industry_scores.keys()):
        scores_list = industry_scores[industry]
        if scores_list:
            avg = sum(scores_list) / len(scores_list)
            min_score = min(scores_list)
            max_score = max(scores_list)
            count = len(scores_list)
            print(f"{industry:<25} {avg:>6.2f}      {count:>4} companies   {min_score:.2f} - {max_score:.2f}")


def show_role_distribution(conn: sqlite3.Connection):
    """Show distribution of users by role."""
    print_section("USER ROLE DISTRIBUTION")

    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            role,
            COUNT(*) as count
        FROM users
        WHERE company_id IN (
            SELECT id FROM companies WHERE domain LIKE '%.cterminal.com'
        )
        AND is_pe_admin = 0
        GROUP BY role
        ORDER BY count DESC
    """)

    roles = cursor.fetchall()
    total = sum(count for _, count in roles)

    print(f"\n{'Role':<20} {'Count':<10} {'Percentage'}")
    print("-"*50)

    for role, count in roles:
        percentage = (count / total * 100) if total > 0 else 0
        print(f"{role:<20} {count:<10} {percentage:.1f}%")

    print("-"*50)
    print(f"{'Total':<20} {total}")


def main():
    """Main execution function."""
    print("="*80)
    print(" MOCK DATA VERIFICATION REPORT")
    print("="*80)
    print(f" Database: {DATABASE}")

    conn = sqlite3.connect(DATABASE)

    try:
        show_company_overview(conn)
        show_sample_users(conn)
        show_role_distribution(conn)
        show_oars_progression(conn)
        show_industry_comparison(conn)
        show_assessment_sample(conn)

        print("\n" + "="*80)
        print(" END OF REPORT")
        print("="*80 + "\n")

    finally:
        conn.close()


if __name__ == '__main__':
    main()

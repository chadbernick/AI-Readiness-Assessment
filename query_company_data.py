#!/usr/bin/env python3
"""
Query Company Data - Helper script to explore specific companies
"""

import sqlite3
import sys
from typing import Optional

DATABASE = 'ai_readiness.db'


def list_companies(conn: sqlite3.Connection):
    """List all companies with their IDs."""
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, name, domain
        FROM companies
        WHERE domain LIKE '%.cterminal.com'
        ORDER BY name
    """)

    companies = cursor.fetchall()

    print("\nAvailable Companies:")
    print("="*80)
    print(f"{'ID':<5} {'Name':<40} {'Domain'}")
    print("-"*80)

    for company_id, name, domain in companies:
        print(f"{company_id:<5} {name:<40} {domain}")

    print("="*80)


def show_company_details(conn: sqlite3.Connection, company_name: str):
    """Show detailed information about a specific company."""
    cursor = conn.cursor()

    # Get company info
    cursor.execute("""
        SELECT id, name, domain, created_at, status, subscription_tier
        FROM companies
        WHERE name LIKE ?
        OR domain LIKE ?
    """, (f"%{company_name}%", f"%{company_name}%"))

    company = cursor.fetchone()

    if not company:
        print(f"\nCompany not found: {company_name}")
        return

    company_id, name, domain, created_at, status, tier = company

    print("\n" + "="*80)
    print(f" COMPANY DETAILS: {name}")
    print("="*80)
    print(f"Company ID: {company_id}")
    print(f"Domain: {domain}")
    print(f"Status: {status}")
    print(f"Subscription: {tier}")
    print(f"Created: {created_at}")

    # Show users
    print("\n" + "-"*80)
    print("USERS")
    print("-"*80)

    cursor.execute("""
        SELECT
            first_name || ' ' || last_name as name,
            email,
            role,
            status,
            created_at
        FROM users
        WHERE company_id = ?
        AND is_pe_admin = 0
        ORDER BY role, last_name
    """, (company_id,))

    users = cursor.fetchall()

    print(f"{'Name':<25} {'Email':<40} {'Role':<15} {'Status'}")
    for name, email, role, status, created in users:
        print(f"{name:<25} {email:<40} {role:<15} {status}")

    print(f"\nTotal Users: {len(users)}")

    # Show OARS progression
    print("\n" + "-"*80)
    print("OARS SCORE PROGRESSION")
    print("-"*80)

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

    print(f"{'Month':<12} {'OARS':<8} {'Builder':<10} {'Business':<10} {'Manager'}")
    print("-"*60)

    for month, oars, builder, business, manager in scores:
        oars_str = f"{oars:.2f}" if oars else "N/A"
        builder_str = f"{builder:.2f}" if builder else "N/A"
        business_str = f"{business:.2f}" if business else "N/A"
        manager_str = f"{manager:.2f}" if manager else "N/A"
        print(f"{month:<12} {oars_str:<8} {builder_str:<10} {business_str:<10} {manager_str}")

    # Show latest assessment details by role
    print("\n" + "-"*80)
    print("LATEST MONTH BREAKDOWN BY ROLE (2025-11)")
    print("-"*80)

    for role in ['builder', 'business_user', 'manager']:
        cursor.execute("""
            SELECT
                cs.category_name,
                AVG(cs.score) as avg_score,
                COUNT(DISTINCT a.user_id) as user_count
            FROM assessments a
            JOIN category_scores cs ON a.id = cs.assessment_id
            WHERE a.company_id = ?
            AND a.assessment_month = '2025-11'
            AND a.role_type = ?
            GROUP BY cs.category_name
            ORDER BY cs.category_name
        """, (company_id, role))

        categories = cursor.fetchall()

        if categories:
            print(f"\n{role.upper().replace('_', ' ')}:")
            print(f"{'Category':<45} {'Avg Score':<12} {'Users'}")
            for category, avg_score, user_count in categories:
                print(f"{category:<45} {avg_score:>6.2f}       {user_count:>4}")

    print("\n" + "="*80)


def main():
    """Main execution function."""
    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python query_company_data.py list")
        print("  python query_company_data.py <company_name>")
        print("\nExamples:")
        print("  python query_company_data.py list")
        print("  python query_company_data.py 'CloudOps'")
        print("  python query_company_data.py 'HealthTech'")
        sys.exit(1)

    conn = sqlite3.connect(DATABASE)

    try:
        command = sys.argv[1]

        if command.lower() == 'list':
            list_companies(conn)
        else:
            show_company_details(conn, command)

    finally:
        conn.close()


if __name__ == '__main__':
    main()

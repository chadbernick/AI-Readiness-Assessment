#!/usr/bin/env python3
"""
Inspect Mock Assessment Data
Quick data inspection tool to verify generated assessment data
"""

import sqlite3
from typing import List, Tuple

DATABASE = 'ai_readiness.db'


def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)


def query_database(query: str, params: tuple = ()) -> List[Tuple]:
    """Execute a query and return results"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()
    cursor.execute(query, params)
    results = cursor.fetchall()
    db.close()
    return results


def show_overview():
    """Display overall statistics"""
    print_section("OVERVIEW")

    queries = [
        ("Active Users", "SELECT COUNT(*) FROM users WHERE system_role='user' AND status='active'"),
        ("Total Assessments", "SELECT COUNT(*) FROM assessments"),
        ("Total Category Scores", "SELECT COUNT(*) FROM category_scores"),
        ("OARS Score Entries", "SELECT COUNT(*) FROM oars_scores"),
        ("Companies with Data", "SELECT COUNT(DISTINCT company_id) FROM assessments"),
        ("Assessment Months", "SELECT COUNT(DISTINCT assessment_month) FROM assessments"),
    ]

    for label, query in queries:
        result = query_database(query)
        print(f"  {label:.<40} {result[0][0]:>6}")


def show_user_coverage():
    """Show assessment coverage by user"""
    print_section("USER COVERAGE")

    query = """
        SELECT
            u.email,
            u.role,
            c.name,
            COUNT(DISTINCT a.assessment_month) as months_covered,
            COUNT(a.id) as total_assessments
        FROM users u
        LEFT JOIN assessments a ON u.id = a.user_id
        JOIN companies c ON u.company_id = c.id
        WHERE u.system_role = 'user' AND u.status = 'active'
        GROUP BY u.id
        ORDER BY months_covered DESC, u.email
    """

    results = query_database(query)

    print(f"\n  {'Email':<40} {'Role':<15} {'Company':<20} {'Months':<8} {'Assessments'}")
    print("  " + "-"*100)

    for email, role, company, months, assessments in results:
        print(f"  {email:<40} {role:<15} {company:<20} {months:<8} {assessments}")


def show_monthly_progression():
    """Show OARS progression over time"""
    print_section("MONTHLY OARS PROGRESSION")

    query = """
        SELECT
            assessment_month,
            COUNT(DISTINCT company_id) as companies,
            ROUND(AVG(overall_oars), 2) as avg_oars,
            ROUND(MIN(overall_oars), 2) as min_oars,
            ROUND(MAX(overall_oars), 2) as max_oars,
            ROUND(AVG(builder_avg), 2) as avg_builder,
            ROUND(AVG(business_user_avg), 2) as avg_business,
            ROUND(AVG(manager_avg), 2) as avg_manager
        FROM oars_scores
        WHERE assessment_month LIKE '2025-%'
        GROUP BY assessment_month
        ORDER BY assessment_month
    """

    results = query_database(query)

    print(f"\n  {'Month':<12} {'Cos':<5} {'Avg OARS':<10} {'Min':<7} {'Max':<7} {'Builder':<9} {'Business':<9} {'Manager'}")
    print("  " + "-"*85)

    for month, companies, avg, min_val, max_val, builder, business, manager in results:
        print(f"  {month:<12} {companies:<5} {avg:<10} {min_val:<7} {max_val:<7} {builder:<9} {business:<9} {manager}")


def show_company_comparison():
    """Compare companies by OARS performance"""
    print_section("COMPANY PERFORMANCE COMPARISON")

    query = """
        SELECT
            c.name,
            ROUND(AVG(o.overall_oars), 2) as avg_oars,
            ROUND(MIN(o.overall_oars), 2) as min_oars,
            ROUND(MAX(o.overall_oars), 2) as max_oars,
            COUNT(DISTINCT o.assessment_month) as months
        FROM companies c
        JOIN oars_scores o ON c.id = o.company_id
        GROUP BY c.id
        ORDER BY avg_oars DESC
    """

    results = query_database(query)

    print(f"\n  {'Company':<30} {'Avg OARS':<12} {'Min':<8} {'Max':<8} {'Months'}")
    print("  " + "-"*70)

    for company, avg, min_val, max_val, months in results:
        # Create simple progress bar
        bar_length = int(avg * 10)
        bar = "█" * bar_length + "░" * (40 - bar_length)
        print(f"  {company:<30} {avg:<12} {min_val:<8} {max_val:<8} {months}")
        print(f"    {bar} ({avg:.2f})")


def show_role_distribution():
    """Show assessment distribution by role"""
    print_section("ROLE DISTRIBUTION")

    query = """
        SELECT
            role_type,
            COUNT(*) as total_assessments,
            COUNT(DISTINCT user_id) as unique_users,
            ROUND(AVG(cat.score), 2) as avg_score
        FROM assessments a
        JOIN category_scores cat ON a.id = cat.assessment_id
        GROUP BY role_type
        ORDER BY role_type
    """

    results = query_database(query)

    print(f"\n  {'Role':<20} {'Assessments':<15} {'Unique Users':<15} {'Avg Score'}")
    print("  " + "-"*70)

    for role, assessments, users, avg_score in results:
        print(f"  {role:<20} {assessments:<15} {users:<15} {avg_score}")


def show_sample_evidence():
    """Show sample evidence text"""
    print_section("SAMPLE EVIDENCE TEXT")

    query = """
        SELECT
            a.role_type,
            cs.category_name,
            cs.score,
            cs.evidence_text
        FROM assessments a
        JOIN category_scores cs ON a.id = cs.assessment_id
        WHERE a.assessment_month = '2025-10'
        LIMIT 10
    """

    results = query_database(query)

    print()
    for i, (role, category, score, evidence) in enumerate(results, 1):
        print(f"  {i}. [{role}] {category} (L{score})")
        print(f"     {evidence}")
        print()


def show_improvement_trends():
    """Show improvement trends for a sample user"""
    print_section("SAMPLE USER IMPROVEMENT TREND")

    # Get a user with full history
    query = """
        SELECT u.id, u.email, u.role
        FROM users u
        JOIN assessments a ON u.id = a.user_id
        WHERE u.system_role = 'user' AND u.status = 'active'
        GROUP BY u.id
        HAVING COUNT(DISTINCT a.assessment_month) >= 5
        LIMIT 1
    """

    user_result = query_database(query)
    if not user_result:
        print("  No users found with sufficient history")
        return

    user_id, email, role = user_result[0]
    print(f"\n  User: {email} ({role})")
    print()

    query = """
        SELECT
            a.assessment_month,
            ROUND(AVG(cs.score), 2) as avg_score,
            MIN(cs.score) as min_score,
            MAX(cs.score) as max_score,
            COUNT(DISTINCT cs.category_name) as categories
        FROM assessments a
        JOIN category_scores cs ON a.id = cs.assessment_id
        WHERE a.user_id = ?
        GROUP BY a.assessment_month
        ORDER BY a.assessment_month
    """

    results = query_database(query, (user_id,))

    print(f"  {'Month':<12} {'Avg Score':<12} {'Range':<15} {'Categories'}")
    print("  " + "-"*60)

    for month, avg, min_val, max_val, categories in results:
        trend = "█" * int(avg * 8)
        print(f"  {month:<12} {avg:<12} L{min_val} - L{max_val:<10} {categories}")
        print(f"    {trend} ({avg:.2f})")


def main():
    """Run all inspection reports"""
    print("\n")
    print("╔" + "═"*68 + "╗")
    print("║" + " "*15 + "MOCK ASSESSMENT DATA INSPECTOR" + " "*23 + "║")
    print("╚" + "═"*68 + "╝")

    show_overview()
    show_user_coverage()
    show_monthly_progression()
    show_company_comparison()
    show_role_distribution()
    show_improvement_trends()
    show_sample_evidence()

    print("\n" + "="*70)
    print("  Inspection Complete")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()

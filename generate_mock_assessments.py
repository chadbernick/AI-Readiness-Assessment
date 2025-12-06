#!/usr/bin/env python3
"""
Generate Mock Assessment Data
Creates realistic historical assessment data for all active users over the last 6 months.

This script:
- Generates assessments for active users across all companies
- Creates realistic scoring patterns showing improvement over time
- Adds variance and company-specific performance patterns
- Computes OARS scores for each company/month
- Is idempotent (safe to run multiple times)
"""

import sqlite3
import random
import json
from datetime import datetime, timedelta
from typing import List, Tuple, Dict, Set
from rubric_config import (
    get_rubric,
    calculate_weighted_average,
    DIMENSION_WEIGHTS,
    BUILDER_CATEGORIES,
    BUSINESS_USER_CATEGORIES,
    MANAGER_CATEGORIES
)

DATABASE = 'ai_readiness.db'

# Company-specific performance modifiers (some companies are further along)
COMPANY_PERFORMANCE_MODIFIERS = {}

# Evidence text templates by category type
EVIDENCE_TEMPLATES = {
    'technical': [
        "Implemented automated testing framework with comprehensive coverage",
        "Designed and deployed production monitoring dashboard",
        "Led technical design review sessions with stakeholders",
        "Developed reusable component library with documentation",
        "Established CI/CD pipeline with automated quality gates",
        "Created comprehensive technical documentation and runbooks",
        "Optimized system performance achieving 40% latency reduction",
        "Built robust error handling and recovery mechanisms"
    ],
    'process': [
        "Established team best practices and standard operating procedures",
        "Implemented systematic code review process with quality checklist",
        "Developed workflow automation reducing manual effort by 35%",
        "Created templates and playbooks for common scenarios",
        "Led knowledge sharing sessions and brown bag presentations",
        "Standardized documentation format across team initiatives",
        "Built feedback loops for continuous process improvement",
        "Coordinated cross-functional alignment on deliverables"
    ],
    'security': [
        "Completed security training and applied PII minimization practices",
        "Implemented secrets management and credential rotation",
        "Conducted threat modeling for AI/ML components",
        "Established red-team testing procedures and vulnerability assessments",
        "Applied data classification and access control policies",
        "Created security review checklist for deployments",
        "Implemented automated security scanning in CI pipeline",
        "Documented security incident response procedures"
    ],
    'data': [
        "Established data quality monitoring and alerting",
        "Implemented data lineage tracking and versioning",
        "Created data validation rules and quality SLAs",
        "Built automated data pipeline with error handling",
        "Developed data governance framework with clear ownership",
        "Standardized data formats and contracts across systems",
        "Implemented data drift detection and monitoring",
        "Created comprehensive data documentation and catalogs"
    ],
    'business': [
        "Defined measurable success metrics aligned to business outcomes",
        "Conducted user research to validate problem-solution fit",
        "Designed A/B experiments to measure feature impact",
        "Tracked ROI metrics showing 25% efficiency improvement",
        "Created business case with clear value proposition",
        "Established feedback mechanisms to capture user satisfaction",
        "Aligned initiatives to strategic business objectives",
        "Presented results to leadership with data-driven insights"
    ],
    'workflow': [
        "Integrated AI tools into daily workflow saving 3-5 hours/week",
        "Created prompt templates for recurring tasks",
        "Automated multi-step processes with approval workflows",
        "Developed verification checklists to ensure output quality",
        "Shared best practices and templates with team members",
        "Tracked productivity improvements with before/after metrics",
        "Applied structured prompting techniques (PAIR framework)",
        "Mentored colleagues on effective AI tool usage"
    ],
    'management': [
        "Developed roadmap with clear prioritization framework",
        "Established quarterly business reviews with AI KPIs",
        "Created talent development plans and skill gap assessments",
        "Implemented governance gates for production deployments",
        "Built vendor evaluation framework with TCO analysis",
        "Established team enablement program with regular training",
        "Created budget tracking dashboards and cost optimization plans",
        "Defined outcome-based OKRs tied to business impact"
    ]
}


def get_category_evidence(category_name: str, score: int) -> str:
    """Generate realistic evidence text based on category and score"""

    # Map categories to evidence template types
    category_mapping = {
        'AI Fundamentals & Evals': 'technical',
        'RAG System Design': 'technical',
        'Modeling & Tuning': 'technical',
        'Data Engineering & Quality': 'data',
        'MLOps / LLMOps': 'technical',
        'Security, Privacy, Safety': 'security',
        'App Integration & UX': 'technical',
        'Cost/Latency Engineering': 'technical',
        'Product Thinking & ROI': 'business',
        'Documentation & Reuse': 'process',
        'AI Literacy & Safe Use': 'security',
        'Workflow Integration': 'workflow',
        'Prompting & Verification': 'workflow',
        'Impact on Output': 'business',
        'Data Hygiene': 'data',
        'Template Sharing': 'process',
        'Portfolio Prioritization': 'management',
        'Talent Strategy (Hire vs Upskill)': 'management',
        'Governance & Risk': 'management',
        'Operating Rhythm': 'management',
        'Vendor & Model Strategy': 'management',
        'Enablement & Knowledge': 'management',
        'Budget, Cost & Perf': 'management',
        'Outcome Ownership': 'management'
    }

    evidence_type = category_mapping.get(category_name, 'process')
    templates = EVIDENCE_TEMPLATES.get(evidence_type, EVIDENCE_TEMPLATES['process'])

    base_evidence = random.choice(templates)

    # Add score-appropriate qualifier
    if score <= 1:
        prefix = "Beginning work on:"
    elif score == 2:
        prefix = "Progressing on:"
    elif score == 3:
        prefix = "Established:"
    else:  # score == 4
        prefix = "Excellence achieved:"

    return f"{prefix} {base_evidence}"


def get_company_performance_modifier(company_id: int) -> float:
    """Get or create performance modifier for a company"""
    if company_id not in COMPANY_PERFORMANCE_MODIFIERS:
        # Some companies are ahead, some behind, most average
        modifiers = [-0.4, -0.2, 0.0, 0.0, 0.0, 0.2, 0.4]
        COMPANY_PERFORMANCE_MODIFIERS[company_id] = random.choice(modifiers)

    return COMPANY_PERFORMANCE_MODIFIERS[company_id]


def get_active_users() -> List[Tuple]:
    """Get all active users who should have assessments"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    cursor.execute("""
        SELECT u.id, u.email, u.role, u.company_id, c.name, c.domain
        FROM users u
        JOIN companies c ON u.company_id = c.id
        WHERE u.system_role = 'user'
        AND u.status = 'active'
        AND u.role IN ('builder', 'business_user', 'manager')
        ORDER BY c.id, u.role, u.email
    """)

    users = cursor.fetchall()
    db.close()
    return users


def generate_assessment_for_user(
    user_id: int,
    company_id: int,
    role: str,
    month_offset: int
) -> Tuple[str, datetime, float]:
    """
    Generate assessment parameters for a user for a specific month

    Returns: (assessment_month, assessment_date, base_score)
    """
    # Calculate assessment date (submitted sometime during that month)
    today = datetime.now()
    target_month = today - timedelta(days=30 * month_offset)

    # Random day in that month for submission
    random_day = random.randint(15, 28)  # Mid to late month
    assessment_date = target_month.replace(day=random_day)
    assessment_month = assessment_date.strftime('%Y-%m')

    # Base score increases over time (showing improvement)
    # Start at 1.5-2.0 range, end at 2.5-3.5 range
    progression_factor = (6 - month_offset) / 6  # 0.0 -> 1.0
    base_score = 1.5 + (progression_factor * 1.5)  # 1.5 -> 3.0

    # Add company performance modifier
    company_modifier = get_company_performance_modifier(company_id)
    base_score += company_modifier

    # Add individual variance
    base_score += random.uniform(-0.3, 0.5)

    # Clamp to realistic range
    base_score = max(0.8, min(3.8, base_score))

    return assessment_month, assessment_date, base_score


def check_assessment_exists(user_id: int, role: str, assessment_month: str) -> bool:
    """Check if an assessment already exists"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    cursor.execute("""
        SELECT id FROM assessments
        WHERE user_id = ? AND role_type = ? AND assessment_month = ?
    """, (user_id, role, assessment_month))

    exists = cursor.fetchone() is not None
    db.close()
    return exists


def create_assessment(
    user_id: int,
    company_id: int,
    role: str,
    assessment_month: str,
    assessment_date: datetime,
    base_score: float
) -> bool:
    """
    Create assessment with category scores

    Returns: True if created, False if already exists
    """
    if check_assessment_exists(user_id, role, assessment_month):
        return False

    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    try:
        # Create assessment record
        cursor.execute("""
            INSERT INTO assessments (user_id, company_id, role_type, assessment_month, submitted_at)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, company_id, role, assessment_month, assessment_date))

        assessment_id = cursor.lastrowid

        # Get rubric for this role
        rubric = get_rubric(role)

        # Generate category scores with realistic variance
        for category, config in rubric.items():
            # Each category gets variance around the base score
            category_variance = random.uniform(-0.8, 0.8)
            score_float = base_score + category_variance

            # Convert to integer L0-L4 score
            score = int(round(score_float))
            score = max(0, min(4, score))

            weight = config['weight']

            # Generate appropriate evidence text
            evidence = get_category_evidence(category, score)

            cursor.execute("""
                INSERT INTO category_scores
                (assessment_id, category_name, score, weight, evidence_text, evidence_links)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (assessment_id, category, score, weight, evidence, '[]'))

        db.commit()
        return True

    except Exception as e:
        db.rollback()
        print(f"    ERROR creating assessment: {e}")
        return False

    finally:
        db.close()


def recompute_oars_for_month(company_id: int, assessment_month: str) -> bool:
    """
    Recompute OARS score for a company/month based on all assessments

    Returns: True if computed, False if no data
    """
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    try:
        # Get all scores for this company/month
        cursor.execute("""
            SELECT a.role_type, cs.category_name, cs.score, cs.weight
            FROM assessments a
            JOIN category_scores cs ON a.id = cs.assessment_id
            WHERE a.company_id = ? AND a.assessment_month = ?
        """, (company_id, assessment_month))

        results = cursor.fetchall()

        if not results:
            return False

        # Group by role and category
        role_data = {
            'builder': {},
            'business_user': {},
            'manager': {}
        }

        for role_type, category, score, weight in results:
            if category not in role_data[role_type]:
                role_data[role_type][category] = []
            role_data[role_type][category].append(score)

        # Calculate average for each role
        role_averages = {}

        for role_type in ['builder', 'business_user', 'manager']:
            rubric = get_rubric(role_type)
            category_avgs = {}

            for category, score_list in role_data[role_type].items():
                if score_list:
                    category_avgs[category] = sum(score_list) / len(score_list)

            if category_avgs:
                role_averages[role_type] = calculate_weighted_average(category_avgs, rubric)
            else:
                role_averages[role_type] = 0.0

        # Calculate overall OARS using dimension weights
        overall_oars = (
            role_averages.get('builder', 0) * DIMENSION_WEIGHTS['builder'] +
            role_averages.get('business_user', 0) * DIMENSION_WEIGHTS['business_user'] +
            role_averages.get('manager', 0) * DIMENSION_WEIGHTS['manager']
        )

        # Store OARS scores
        cursor.execute("""
            INSERT OR REPLACE INTO oars_scores
            (company_id, assessment_month, builder_avg, business_user_avg, manager_avg, overall_oars)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            company_id,
            assessment_month,
            role_averages.get('builder', 0),
            role_averages.get('business_user', 0),
            role_averages.get('manager', 0),
            overall_oars
        ))

        db.commit()
        return True

    except Exception as e:
        db.rollback()
        print(f"    ERROR computing OARS: {e}")
        return False

    finally:
        db.close()


def get_statistics() -> Dict:
    """Get statistics about generated data"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    stats = {}

    # Total assessments
    cursor.execute("SELECT COUNT(*) FROM assessments")
    stats['total_assessments'] = cursor.fetchone()[0]

    # Unique users with assessments
    cursor.execute("SELECT COUNT(DISTINCT user_id) FROM assessments")
    stats['users_with_assessments'] = cursor.fetchone()[0]

    # Assessments by role
    cursor.execute("""
        SELECT role_type, COUNT(*)
        FROM assessments
        GROUP BY role_type
    """)
    stats['by_role'] = dict(cursor.fetchall())

    # Companies with OARS data
    cursor.execute("SELECT COUNT(DISTINCT company_id) FROM oars_scores")
    stats['companies_with_oars'] = cursor.fetchone()[0]

    # OARS scores by month
    cursor.execute("""
        SELECT assessment_month, COUNT(*)
        FROM oars_scores
        GROUP BY assessment_month
        ORDER BY assessment_month
    """)
    stats['oars_by_month'] = dict(cursor.fetchall())

    # Average OARS trend
    cursor.execute("""
        SELECT assessment_month, AVG(overall_oars)
        FROM oars_scores
        GROUP BY assessment_month
        ORDER BY assessment_month
    """)
    stats['avg_oars_trend'] = cursor.fetchall()

    db.close()
    return stats


def print_statistics(stats: Dict):
    """Print formatted statistics"""
    print("\n" + "="*60)
    print("STATISTICS")
    print("="*60)

    print(f"\nTotal Assessments: {stats['total_assessments']}")
    print(f"Users with Assessments: {stats['users_with_assessments']}")
    print(f"Companies with OARS Data: {stats['companies_with_oars']}")

    print("\nAssessments by Role:")
    for role, count in stats['by_role'].items():
        print(f"  {role}: {count}")

    print("\nOARS Entries by Month:")
    for month, count in stats['oars_by_month'].items():
        print(f"  {month}: {count} companies")

    print("\nAverage OARS Trend (showing improvement):")
    for month, avg_oars in stats['avg_oars_trend']:
        print(f"  {month}: {avg_oars:.2f}")


def main():
    """Main execution function"""
    print("="*60)
    print("MOCK ASSESSMENT DATA GENERATOR")
    print("="*60)
    print("\nGenerating realistic assessment data for last 6 months...")
    print("This will create assessments showing gradual improvement over time.\n")

    # Get active users
    users = get_active_users()
    print(f"Found {len(users)} active users across companies\n")

    if len(users) == 0:
        print("No active users found. Exiting.")
        return

    # Track progress
    total_created = 0
    total_skipped = 0
    companies_months: Set[Tuple[int, str]] = set()

    # Generate assessments for each user
    for user_id, email, role, company_id, company_name, domain in users:
        print(f"\n{email} ({role}) - {company_name}")

        # Generate 6 months of assessments
        for month_offset in range(6, 0, -1):
            month_str, date, base_score = generate_assessment_for_user(
                user_id, company_id, role, month_offset
            )

            created = create_assessment(
                user_id, company_id, role, month_str, date, base_score
            )

            if created:
                print(f"  Created {month_str}: avg score ~{base_score:.2f}")
                total_created += 1
                companies_months.add((company_id, month_str))
            else:
                print(f"  Skipped {month_str}: already exists")
                total_skipped += 1
                companies_months.add((company_id, month_str))

    # Recompute OARS for all company/month combinations
    print("\n" + "="*60)
    print("COMPUTING OARS SCORES")
    print("="*60)

    oars_computed = 0
    for company_id, month in sorted(companies_months):
        if recompute_oars_for_month(company_id, month):
            print(f"Computed Company {company_id} - {month}")
            oars_computed += 1

    # Print summary
    print("\n" + "="*60)
    print("GENERATION COMPLETE")
    print("="*60)
    print(f"\nAssessments Created: {total_created}")
    print(f"Assessments Skipped (already existed): {total_skipped}")
    print(f"OARS Scores Computed: {oars_computed}")

    # Print detailed statistics
    stats = get_statistics()
    print_statistics(stats)

    print("\n" + "="*60)
    print("Script completed successfully!")
    print("="*60)


if __name__ == '__main__':
    main()

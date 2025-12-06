#!/usr/bin/env python3
"""
AI Readiness Assessment - Migration Validation Script
Version: 3.0
Date: 2025-11-30

Comprehensive validation script to verify the user management migration
was successful and database integrity is maintained.
"""

import sqlite3
import sys
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Any


class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


class ValidationTest:
    """Base class for validation tests"""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.passed = False
        self.message = ""
        self.details = {}

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "description": self.description,
            "passed": self.passed,
            "message": self.message,
            "details": self.details
        }


class MigrationValidator:
    """Validates database migration results"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None
        self.tests: List[ValidationTest] = []
        self.passed_count = 0
        self.failed_count = 0
        self.warning_count = 0

    def connect(self):
        """Connect to database"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            self.conn.execute("PRAGMA foreign_keys = ON")
            self.print_success(f"Connected to database: {self.db_path}")
        except Exception as e:
            self.print_error(f"Failed to connect to database: {e}")
            sys.exit(1)

    def disconnect(self):
        """Disconnect from database"""
        if self.conn:
            self.conn.close()

    def print_header(self, text: str):
        """Print section header"""
        print(f"\n{Colors.BOLD}{Colors.BLUE}{'=' * 80}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.BLUE}{'=' * 80}{Colors.RESET}\n")

    def print_success(self, text: str):
        """Print success message"""
        print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")

    def print_error(self, text: str):
        """Print error message"""
        print(f"{Colors.RED}✗ {text}{Colors.RESET}")

    def print_warning(self, text: str):
        """Print warning message"""
        print(f"{Colors.YELLOW}⚠ {text}{Colors.RESET}")

    def print_info(self, text: str):
        """Print info message"""
        print(f"  {text}")

    def add_test(self, test: ValidationTest):
        """Add test to results"""
        self.tests.append(test)
        if test.passed:
            self.passed_count += 1
            self.print_success(f"{test.name}: {test.message}")
        else:
            self.failed_count += 1
            self.print_error(f"{test.name}: {test.message}")

        if test.details:
            for key, value in test.details.items():
                self.print_info(f"{key}: {value}")

    def test_schema_tables(self):
        """Test that all required tables exist"""
        self.print_header("Schema Validation - Tables")

        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        existing_tables = {row[0] for row in cursor.fetchall()}

        required_tables = [
            'users',
            'companies',
            'assessments',
            'invitations',
            'user_management_audit_log',
            'schema_migrations'
        ]

        for table in required_tables:
            test = ValidationTest(
                f"Table: {table}",
                f"Check if {table} table exists"
            )

            if table in existing_tables:
                test.passed = True
                test.message = "Exists"

                # Get row count
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                test.details['row_count'] = count
            else:
                test.passed = False
                test.message = "Missing"

            self.add_test(test)

    def test_users_columns(self):
        """Test that users table has all required columns"""
        self.print_header("Schema Validation - Users Table Columns")

        cursor = self.conn.cursor()
        cursor.execute("PRAGMA table_info(users)")
        existing_columns = {row[1]: row for row in cursor.fetchall()}

        required_columns = {
            'id': 'INTEGER',
            'email': 'TEXT',
            'password_hash': 'TEXT',
            'first_name': 'TEXT',
            'last_name': 'TEXT',
            'role': 'TEXT',
            'company_id': 'INTEGER',
            'is_pe_admin': 'BOOLEAN',
            'created_at': 'TIMESTAMP',
            'theme': 'TEXT',
            # New columns from migration
            'system_role': 'TEXT',
            'status': 'TEXT',
            'invited_by': 'INTEGER',
            'invited_at': 'TIMESTAMP',
            'last_login_at': 'TIMESTAMP',
            'locked_until': 'TIMESTAMP',
            'failed_login_attempts': 'INTEGER'
        }

        for col_name, expected_type in required_columns.items():
            test = ValidationTest(
                f"Column: users.{col_name}",
                f"Check if {col_name} column exists"
            )

            if col_name in existing_columns:
                test.passed = True
                test.message = "Exists"
                actual_type = existing_columns[col_name][2]
                test.details['type'] = actual_type
            else:
                test.passed = False
                test.message = "Missing"

            self.add_test(test)

    def test_invitations_structure(self):
        """Test invitations table structure"""
        self.print_header("Schema Validation - Invitations Table")

        cursor = self.conn.cursor()
        cursor.execute("PRAGMA table_info(invitations)")
        columns = {row[1]: row for row in cursor.fetchall()}

        required_columns = [
            'id', 'email', 'token', 'invited_by_user_id', 'company_id',
            'system_role', 'assessment_role', 'status',
            'expires_at', 'created_at', 'accepted_at'
        ]

        test = ValidationTest(
            "Invitations Table Structure",
            "Check all required columns exist"
        )

        missing = [col for col in required_columns if col not in columns]
        if missing:
            test.passed = False
            test.message = f"Missing columns: {', '.join(missing)}"
        else:
            test.passed = True
            test.message = "All required columns present"
            test.details['column_count'] = len(columns)

        self.add_test(test)

    def test_indexes(self):
        """Test that performance indexes exist"""
        self.print_header("Schema Validation - Indexes")

        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='index'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        existing_indexes = {row[0] for row in cursor.fetchall()}

        recommended_indexes = [
            'idx_users_system_role',
            'idx_users_status',
            'idx_users_company',
            'idx_invitations_email',
            'idx_invitations_token',
            'idx_invitations_status',
        ]

        for index_name in recommended_indexes:
            test = ValidationTest(
                f"Index: {index_name}",
                f"Check if {index_name} exists"
            )

            if index_name in existing_indexes:
                test.passed = True
                test.message = "Exists"
            else:
                test.passed = False
                test.message = "Missing"

            self.add_test(test)

    def test_views(self):
        """Test that views were created"""
        self.print_header("Schema Validation - Views")

        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='view' ORDER BY name")
        existing_views = {row[0] for row in cursor.fetchall()}

        expected_views = [
            'v_active_users',
            'v_pending_invitations',
            'v_user_hierarchy'
        ]

        for view_name in expected_views:
            test = ValidationTest(
                f"View: {view_name}",
                f"Check if {view_name} exists"
            )

            if view_name in existing_views:
                test.passed = True
                test.message = "Exists"

                # Try to query the view
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {view_name}")
                    count = cursor.fetchone()[0]
                    test.details['row_count'] = count
                except Exception as e:
                    test.passed = False
                    test.message = f"View exists but query failed: {e}"
            else:
                test.passed = False
                test.message = "Missing"

            self.add_test(test)

    def test_triggers(self):
        """Test that triggers were created"""
        self.print_header("Schema Validation - Triggers")

        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='trigger' ORDER BY name")
        existing_triggers = {row[0] for row in cursor.fetchall()}

        expected_triggers = [
            'trg_expire_invitations',
            'trg_prevent_accepted_invitation_changes',
            'trg_log_user_status_change',
            'trg_log_user_role_change',
        ]

        for trigger_name in expected_triggers:
            test = ValidationTest(
                f"Trigger: {trigger_name}",
                f"Check if {trigger_name} exists"
            )

            if trigger_name in existing_triggers:
                test.passed = True
                test.message = "Exists"
            else:
                test.passed = False
                test.message = "Missing"

            self.add_test(test)

    def test_data_migration(self):
        """Test that existing data was migrated correctly"""
        self.print_header("Data Migration Validation")

        cursor = self.conn.cursor()

        # Test 1: All users have system_role
        test = ValidationTest(
            "Users - System Role",
            "All users must have a system_role"
        )
        cursor.execute("SELECT COUNT(*) FROM users WHERE system_role IS NULL")
        null_count = cursor.fetchone()[0]

        if null_count == 0:
            test.passed = True
            test.message = "All users have system_role"

            # Count by role
            cursor.execute("SELECT system_role, COUNT(*) FROM users GROUP BY system_role")
            role_counts = dict(cursor.fetchall())
            test.details = role_counts
        else:
            test.passed = False
            test.message = f"{null_count} users with NULL system_role"

        self.add_test(test)

        # Test 2: All users have status
        test = ValidationTest(
            "Users - Status",
            "All users must have a status"
        )
        cursor.execute("SELECT COUNT(*) FROM users WHERE status IS NULL")
        null_count = cursor.fetchone()[0]

        if null_count == 0:
            test.passed = True
            test.message = "All users have status"

            cursor.execute("SELECT status, COUNT(*) FROM users GROUP BY status")
            status_counts = dict(cursor.fetchall())
            test.details = status_counts
        else:
            test.passed = False
            test.message = f"{null_count} users with NULL status"

        self.add_test(test)

        # Test 3: PE admins mapped correctly
        test = ValidationTest(
            "Users - PE Admin Mapping",
            "Users with is_pe_admin=1 should have system_role='pe_admin'"
        )
        cursor.execute("""
            SELECT COUNT(*) FROM users
            WHERE is_pe_admin = 1 AND system_role != 'pe_admin'
        """)
        mismatch_count = cursor.fetchone()[0]

        if mismatch_count == 0:
            test.passed = True
            test.message = "PE admin mapping correct"

            cursor.execute("SELECT COUNT(*) FROM users WHERE system_role = 'pe_admin'")
            pe_admin_count = cursor.fetchone()[0]
            test.details['pe_admin_count'] = pe_admin_count
        else:
            test.passed = False
            test.message = f"{mismatch_count} PE admins not mapped correctly"

        self.add_test(test)

        # Test 4: Companies have status
        test = ValidationTest(
            "Companies - Status",
            "All companies should have status"
        )
        cursor.execute("PRAGMA table_info(companies)")
        columns = {row[1] for row in cursor.fetchall()}

        if 'status' in columns:
            cursor.execute("SELECT COUNT(*) FROM companies WHERE status IS NULL")
            null_count = cursor.fetchone()[0]

            if null_count == 0:
                test.passed = True
                test.message = "All companies have status"

                cursor.execute("SELECT status, COUNT(*) FROM companies GROUP BY status")
                status_counts = dict(cursor.fetchall())
                test.details = status_counts
            else:
                test.passed = False
                test.message = f"{null_count} companies with NULL status"
        else:
            test.passed = False
            test.message = "Companies table missing status column"

        self.add_test(test)

    def test_data_integrity(self):
        """Test data integrity and foreign key constraints"""
        self.print_header("Data Integrity Validation")

        cursor = self.conn.cursor()

        # Test 1: Foreign key check
        test = ValidationTest(
            "Foreign Key Constraints",
            "No foreign key violations"
        )
        cursor.execute("PRAGMA foreign_key_check")
        violations = cursor.fetchall()

        if not violations:
            test.passed = True
            test.message = "No foreign key violations"
        else:
            test.passed = False
            test.message = f"Found {len(violations)} foreign key violations"
            test.details['violations'] = str(violations[:5])  # Show first 5

        self.add_test(test)

        # Test 2: Users without companies
        test = ValidationTest(
            "User-Company Relationships",
            "All users must belong to a valid company"
        )
        cursor.execute("""
            SELECT COUNT(*) FROM users u
            LEFT JOIN companies c ON u.company_id = c.id
            WHERE c.id IS NULL
        """)
        orphaned_users = cursor.fetchone()[0]

        if orphaned_users == 0:
            test.passed = True
            test.message = "All users have valid companies"
        else:
            test.passed = False
            test.message = f"{orphaned_users} users without valid companies"

        self.add_test(test)

        # Test 3: Assessments integrity
        test = ValidationTest(
            "Assessment-User Relationships",
            "All assessments must reference valid users"
        )
        cursor.execute("""
            SELECT COUNT(*) FROM assessments a
            LEFT JOIN users u ON a.user_id = u.id
            WHERE u.id IS NULL
        """)
        orphaned_assessments = cursor.fetchone()[0]

        if orphaned_assessments == 0:
            test.passed = True
            test.message = "All assessments reference valid users"

            cursor.execute("SELECT COUNT(*) FROM assessments")
            total_assessments = cursor.fetchone()[0]
            test.details['total_assessments'] = total_assessments
        else:
            test.passed = False
            test.message = f"{orphaned_assessments} assessments with invalid user references"

        self.add_test(test)

        # Test 4: Invitation referential integrity
        test = ValidationTest(
            "Invitation-User Relationships",
            "All invitations must reference valid users and companies"
        )

        # Check inviter references
        cursor.execute("""
            SELECT COUNT(*) FROM invitations i
            LEFT JOIN users u ON i.invited_by_user_id = u.id
            WHERE u.id IS NULL
        """)
        invalid_inviter = cursor.fetchone()[0]

        # Check company references
        cursor.execute("""
            SELECT COUNT(*) FROM invitations i
            LEFT JOIN companies c ON i.company_id = c.id
            WHERE c.id IS NULL
        """)
        invalid_company = cursor.fetchone()[0]

        if invalid_inviter == 0 and invalid_company == 0:
            test.passed = True
            test.message = "All invitations reference valid users and companies"

            cursor.execute("SELECT COUNT(*) FROM invitations")
            total_invitations = cursor.fetchone()[0]
            test.details['total_invitations'] = total_invitations
        else:
            test.passed = False
            errors = []
            if invalid_inviter > 0:
                errors.append(f"{invalid_inviter} invalid inviters")
            if invalid_company > 0:
                errors.append(f"{invalid_company} invalid companies")
            test.message = ", ".join(errors)

        self.add_test(test)

    def test_constraints(self):
        """Test database constraints"""
        self.print_header("Constraint Validation")

        cursor = self.conn.cursor()

        # Test 1: Unique email constraint
        test = ValidationTest(
            "Unique Email Constraint",
            "No duplicate emails in users table"
        )
        cursor.execute("""
            SELECT email, COUNT(*) as count
            FROM users
            GROUP BY LOWER(email)
            HAVING count > 1
        """)
        duplicates = cursor.fetchall()

        if not duplicates:
            test.passed = True
            test.message = "All emails are unique"
        else:
            test.passed = False
            test.message = f"Found {len(duplicates)} duplicate emails"
            test.details['duplicates'] = str(duplicates[:5])

        self.add_test(test)

        # Test 2: Valid system_role values
        test = ValidationTest(
            "Valid System Roles",
            "All system_role values are valid"
        )
        cursor.execute("""
            SELECT COUNT(*) FROM users
            WHERE system_role NOT IN ('pe_admin', 'company_admin', 'user')
        """)
        invalid_count = cursor.fetchone()[0]

        if invalid_count == 0:
            test.passed = True
            test.message = "All system_role values are valid"
        else:
            test.passed = False
            test.message = f"{invalid_count} users with invalid system_role"

        self.add_test(test)

        # Test 3: Valid status values
        test = ValidationTest(
            "Valid User Status",
            "All status values are valid"
        )
        cursor.execute("""
            SELECT COUNT(*) FROM users
            WHERE status NOT IN ('active', 'inactive', 'disabled')
        """)
        invalid_count = cursor.fetchone()[0]

        if invalid_count == 0:
            test.passed = True
            test.message = "All status values are valid"
        else:
            test.passed = False
            test.message = f"{invalid_count} users with invalid status"

        self.add_test(test)

        # Test 4: Valid invitation status
        test = ValidationTest(
            "Valid Invitation Status",
            "All invitation status values are valid"
        )
        cursor.execute("""
            SELECT COUNT(*) FROM invitations
            WHERE status NOT IN ('pending', 'accepted', 'expired', 'revoked')
        """)
        invalid_count = cursor.fetchone()[0]

        if invalid_count == 0:
            test.passed = True
            test.message = "All invitation status values are valid"
        else:
            test.passed = False
            test.message = f"{invalid_count} invitations with invalid status"

        self.add_test(test)

    def test_performance(self):
        """Test query performance with indexes"""
        self.print_header("Performance Validation")

        cursor = self.conn.cursor()

        # Test index usage
        queries = [
            ("Users by system_role", "SELECT * FROM users WHERE system_role = 'pe_admin'", "idx_users_system_role"),
            ("Users by status", "SELECT * FROM users WHERE status = 'active'", "idx_users_status"),
            ("Invitations by token", "SELECT * FROM invitations WHERE token = 'test'", "idx_invitations_token"),
        ]

        for name, query, expected_index in queries:
            test = ValidationTest(
                f"Index Usage: {name}",
                f"Query should use {expected_index}"
            )

            try:
                cursor.execute(f"EXPLAIN QUERY PLAN {query}")
                plan = cursor.fetchall()
                plan_str = " ".join([str(row) for row in plan])

                if expected_index in plan_str or "USING INDEX" in plan_str:
                    test.passed = True
                    test.message = "Index is used"
                    test.details['query_plan'] = plan_str[:100]
                else:
                    test.passed = False
                    test.message = "Index may not be used"
                    test.details['query_plan'] = plan_str[:100]
            except Exception as e:
                test.passed = False
                test.message = f"Failed to check query plan: {e}"

            self.add_test(test)

    def generate_report(self) -> Dict:
        """Generate validation report"""
        return {
            "timestamp": datetime.now().isoformat(),
            "database": self.db_path,
            "summary": {
                "total_tests": len(self.tests),
                "passed": self.passed_count,
                "failed": self.failed_count,
                "success_rate": f"{(self.passed_count / len(self.tests) * 100):.1f}%" if self.tests else "0%"
            },
            "tests": [test.to_dict() for test in self.tests]
        }

    def save_report(self, report: Dict, output_path: str = None):
        """Save validation report to file"""
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"validation_report_{timestamp}.json"

        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)

        self.print_success(f"Validation report saved to: {output_path}")

    def run_all_tests(self):
        """Run all validation tests"""
        self.print_header("Migration Validation - Starting")
        self.print_info(f"Database: {self.db_path}")
        self.print_info(f"Timestamp: {datetime.now().isoformat()}\n")

        self.connect()

        try:
            # Run all test suites
            self.test_schema_tables()
            self.test_users_columns()
            self.test_invitations_structure()
            self.test_indexes()
            self.test_views()
            self.test_triggers()
            self.test_data_migration()
            self.test_data_integrity()
            self.test_constraints()
            self.test_performance()

            # Generate and save report
            report = self.generate_report()
            self.save_report(report)

            # Print summary
            self.print_header("Validation Summary")
            print(f"Total Tests: {len(self.tests)}")
            self.print_success(f"Passed: {self.passed_count}")
            if self.failed_count > 0:
                self.print_error(f"Failed: {self.failed_count}")
            print(f"Success Rate: {report['summary']['success_rate']}\n")

            if self.failed_count == 0:
                self.print_header("✓ ALL VALIDATIONS PASSED")
                return True
            else:
                self.print_header("✗ SOME VALIDATIONS FAILED")
                self.print_warning("Review the failed tests above and the validation report")
                return False

        finally:
            self.disconnect()


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Validate AI Readiness database migration"
    )
    parser.add_argument(
        '--db',
        default='ai_readiness.db',
        help='Path to database file (default: ai_readiness.db)'
    )
    parser.add_argument(
        '--output',
        help='Output path for validation report (optional)'
    )

    args = parser.parse_args()

    # Run validation
    validator = MigrationValidator(args.db)
    success = validator.run_all_tests()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

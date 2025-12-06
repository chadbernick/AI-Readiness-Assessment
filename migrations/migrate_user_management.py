#!/usr/bin/env python3
"""
AI Readiness Assessment - User Management Migration Script
Version: 3.0
Date: 2025-11-30

This script safely migrates the database schema to support comprehensive
user management with PE Admin, Company Admin roles, and invitation system.

Safety Features:
- Automatic backup before migration
- Transaction-based execution (all-or-nothing)
- Data validation at each step
- Rollback capability
- Dry-run mode for testing
"""

import sqlite3
import sys
import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import hashlib
import secrets


class MigrationError(Exception):
    """Custom exception for migration failures"""
    pass


class UserManagementMigration:
    """Handles the user management schema migration"""

    def __init__(self, db_path: str, dry_run: bool = False):
        self.db_path = db_path
        self.dry_run = dry_run
        self.backup_path = None
        self.conn = None
        self.migration_log = []

    def log(self, message: str, level: str = "INFO"):
        """Log migration progress"""
        timestamp = datetime.now().isoformat()
        log_entry = f"[{timestamp}] [{level}] {message}"
        self.migration_log.append(log_entry)
        print(log_entry)

    def connect(self):
        """Establish database connection"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            # Enable foreign key constraints
            self.conn.execute("PRAGMA foreign_keys = ON")
            self.log(f"Connected to database: {self.db_path}")
        except Exception as e:
            raise MigrationError(f"Failed to connect to database: {e}")

    def disconnect(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            self.log("Disconnected from database")

    def create_backup(self) -> str:
        """Create a backup of the database before migration"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.backup_path = f"{self.db_path}.backup_{timestamp}"

            # Create backup using sqlite3 backup API
            backup_conn = sqlite3.connect(self.backup_path)
            with backup_conn:
                self.conn.backup(backup_conn)
            backup_conn.close()

            self.log(f"Database backup created: {self.backup_path}", "SUCCESS")
            return self.backup_path
        except Exception as e:
            raise MigrationError(f"Failed to create backup: {e}")

    def validate_prerequisites(self):
        """Validate that the database is in the expected state"""
        self.log("Validating prerequisites...")

        cursor = self.conn.cursor()

        # Check required tables exist
        required_tables = ['users', 'companies', 'assessments']
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        existing_tables = {row[0] for row in cursor.fetchall()}

        for table in required_tables:
            if table not in existing_tables:
                raise MigrationError(f"Required table '{table}' does not exist")

        # Check users table has expected columns
        cursor.execute("PRAGMA table_info(users)")
        user_columns = {row[1] for row in cursor.fetchall()}
        required_user_cols = {'id', 'email', 'password_hash', 'company_id', 'role', 'is_pe_admin'}

        missing_cols = required_user_cols - user_columns
        if missing_cols:
            raise MigrationError(f"Users table missing columns: {missing_cols}")

        # Check if migration already applied
        if 'system_role' in user_columns:
            raise MigrationError("Migration already applied (system_role column exists)")

        # Validate data integrity
        cursor.execute("SELECT COUNT(*) FROM users WHERE company_id IS NULL")
        null_company_count = cursor.fetchone()[0]
        if null_company_count > 0:
            raise MigrationError(f"Found {null_company_count} users with NULL company_id")

        self.log("Prerequisites validation passed", "SUCCESS")

    def get_existing_users_snapshot(self) -> List[Dict]:
        """Capture snapshot of existing users for validation"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users ORDER BY id")
        return [dict(row) for row in cursor.fetchall()]

    def execute_sql_file(self, sql_file_path: str):
        """Execute SQL commands from a file"""
        self.log(f"Executing SQL file: {sql_file_path}")

        try:
            with open(sql_file_path, 'r') as f:
                sql_script = f.read()

            # Split on semicolons but handle multi-line statements and triggers
            statements = []
            current = []
            in_trigger = False
            in_view = False

            for line in sql_script.split('\n'):
                # Skip comments and empty lines
                stripped = line.strip()
                if not stripped or stripped.startswith('--'):
                    continue

                current.append(line)

                # Track when we're inside a trigger or view definition
                if 'CREATE TRIGGER' in stripped.upper():
                    in_trigger = True
                elif 'CREATE VIEW' in stripped.upper():
                    in_view = True

                # Only end statement on semicolon if we're not inside a trigger/view,
                # or if we've reached the END of a trigger/view
                if stripped.endswith(';'):
                    if in_trigger and stripped.upper().startswith('END'):
                        # End of trigger
                        statements.append('\n'.join(current))
                        current = []
                        in_trigger = False
                    elif in_view:
                        # Views end with a semicolon
                        statements.append('\n'.join(current))
                        current = []
                        in_view = False
                    elif not in_trigger and not in_view:
                        # Regular statement
                        statements.append('\n'.join(current))
                        current = []

            # Execute each statement
            cursor = self.conn.cursor()
            for i, statement in enumerate(statements, 1):
                try:
                    cursor.execute(statement)
                    self.log(f"Executed statement {i}/{len(statements)}")
                except sqlite3.Error as e:
                    # Check if error is due to column already existing (safe to ignore in some cases)
                    if "duplicate column name" in str(e).lower():
                        self.log(f"Column already exists (skipping): {e}", "WARNING")
                    else:
                        raise MigrationError(f"SQL Error in statement {i}: {e}\nStatement: {statement[:100]}...")

            self.log(f"Successfully executed {len(statements)} SQL statements", "SUCCESS")

        except FileNotFoundError:
            raise MigrationError(f"SQL file not found: {sql_file_path}")
        except Exception as e:
            raise MigrationError(f"Failed to execute SQL file: {e}")

    def migrate_existing_user_data(self):
        """Migrate existing user data to new schema"""
        self.log("Migrating existing user data...")

        cursor = self.conn.cursor()

        # Step 1: Set system_role based on is_pe_admin flag
        cursor.execute("""
            UPDATE users
            SET system_role = CASE
                WHEN is_pe_admin = 1 THEN 'pe_admin'
                ELSE 'user'
            END
            WHERE system_role IS NULL OR system_role = 'user'
        """)
        pe_admin_count = cursor.execute("SELECT COUNT(*) FROM users WHERE system_role = 'pe_admin'").fetchone()[0]
        self.log(f"Set {pe_admin_count} users as PE admins")

        # Step 2: Set all existing users to 'active' status
        cursor.execute("""
            UPDATE users
            SET status = 'active'
            WHERE status IS NULL
        """)
        active_count = cursor.execute("SELECT COUNT(*) FROM users WHERE status = 'active'").fetchone()[0]
        self.log(f"Set {active_count} users to active status")

        # Step 3: Set failed_login_attempts to 0 for all existing users
        cursor.execute("""
            UPDATE users
            SET failed_login_attempts = 0
            WHERE failed_login_attempts IS NULL
        """)

        # Step 4: Validate migration
        cursor.execute("""
            SELECT COUNT(*) FROM users
            WHERE system_role IS NULL
            OR status IS NULL
        """)
        invalid_count = cursor.fetchone()[0]
        if invalid_count > 0:
            raise MigrationError(f"Found {invalid_count} users with NULL system_role or status after migration")

        self.log("User data migration completed successfully", "SUCCESS")

    def migrate_companies_data(self):
        """Migrate existing companies to new schema"""
        self.log("Migrating companies data...")

        cursor = self.conn.cursor()

        # Check if columns exist first
        cursor.execute("PRAGMA table_info(companies)")
        company_columns = {row[1] for row in cursor.fetchall()}

        if 'status' in company_columns:
            # Set all companies to 'active' status
            cursor.execute("""
                UPDATE companies
                SET status = 'active'
                WHERE status IS NULL
            """)

            # Set default values for new columns
            cursor.execute("""
                UPDATE companies
                SET subscription_tier = 'standard',
                    max_users = 100
                WHERE subscription_tier IS NULL
            """)

            company_count = cursor.execute("SELECT COUNT(*) FROM companies WHERE status = 'active'").fetchone()[0]
            self.log(f"Set {company_count} companies to active status")

    def validate_migration(self):
        """Validate that migration was successful"""
        self.log("Validating migration results...")

        cursor = self.conn.cursor()

        # Check all new columns exist
        cursor.execute("PRAGMA table_info(users)")
        user_columns = {row[1] for row in cursor.fetchall()}
        required_new_cols = {'system_role', 'status', 'invited_by', 'invited_at'}

        missing_cols = required_new_cols - user_columns
        if missing_cols:
            raise MigrationError(f"Migration incomplete - missing columns: {missing_cols}")

        # Check invitations table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='invitations'")
        if not cursor.fetchone():
            raise MigrationError("Invitations table was not created")

        # Check all users have valid system_role and status
        cursor.execute("""
            SELECT COUNT(*) FROM users
            WHERE system_role NOT IN ('pe_admin', 'company_admin', 'user')
            OR status NOT IN ('active', 'inactive', 'disabled')
        """)
        invalid_count = cursor.fetchone()[0]
        if invalid_count > 0:
            raise MigrationError(f"Found {invalid_count} users with invalid system_role or status")

        # Check indexes were created
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='index' AND name LIKE 'idx_users_system_role'
        """)
        if not cursor.fetchone():
            self.log("Warning: Some indexes may not have been created", "WARNING")

        # Validate foreign key constraints
        cursor.execute("PRAGMA foreign_key_check")
        fk_violations = cursor.fetchall()
        if fk_violations:
            raise MigrationError(f"Foreign key violations detected: {fk_violations}")

        self.log("Migration validation passed", "SUCCESS")

    def generate_migration_report(self) -> Dict:
        """Generate a report of the migration"""
        cursor = self.conn.cursor()

        # Count users by system_role
        cursor.execute("""
            SELECT system_role, COUNT(*) as count
            FROM users
            GROUP BY system_role
        """)
        users_by_role = dict(cursor.fetchall())

        # Count users by status
        cursor.execute("""
            SELECT status, COUNT(*) as count
            FROM users
            GROUP BY status
        """)
        users_by_status = dict(cursor.fetchall())

        # Count companies
        cursor.execute("SELECT COUNT(*) FROM companies")
        company_count = cursor.fetchone()[0]

        # Check if audit log has entries
        cursor.execute("SELECT COUNT(*) FROM user_management_audit_log")
        audit_log_count = cursor.fetchone()[0]

        report = {
            "migration_date": datetime.now().isoformat(),
            "database_path": self.db_path,
            "backup_path": self.backup_path,
            "dry_run": self.dry_run,
            "users_by_system_role": users_by_role,
            "users_by_status": users_by_status,
            "total_users": sum(users_by_role.values()),
            "total_companies": company_count,
            "audit_log_entries": audit_log_count,
            "migration_log": self.migration_log
        }

        return report

    def save_report(self, report: Dict, output_path: str = None):
        """Save migration report to file"""
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"migration_report_{timestamp}.json"

        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)

        self.log(f"Migration report saved to: {output_path}", "SUCCESS")

    def run(self):
        """Execute the complete migration process"""
        try:
            self.log("=" * 80)
            self.log("Starting User Management Migration")
            self.log(f"Database: {self.db_path}")
            self.log(f"Dry Run: {self.dry_run}")
            self.log("=" * 80)

            # Step 1: Connect to database
            self.connect()

            # Step 2: Validate prerequisites
            self.validate_prerequisites()

            # Step 3: Capture snapshot of existing data
            users_snapshot = self.get_existing_users_snapshot()
            self.log(f"Captured snapshot of {len(users_snapshot)} existing users")

            # Step 4: Create backup
            if not self.dry_run:
                self.create_backup()

            # Step 5: Start transaction
            if self.dry_run:
                self.log("DRY RUN MODE - No changes will be committed", "WARNING")

            try:
                # Step 6: Execute schema migration SQL
                sql_file = Path(__file__).parent / "schema_update_user_management.sql"
                self.execute_sql_file(str(sql_file))

                # Step 7: Migrate existing user data
                self.migrate_existing_user_data()

                # Step 8: Migrate companies data
                self.migrate_companies_data()

                # Step 9: Validate migration
                self.validate_migration()

                # Step 10: Commit or rollback
                if self.dry_run:
                    self.conn.rollback()
                    self.log("DRY RUN - All changes rolled back", "WARNING")
                else:
                    self.conn.commit()
                    self.log("Migration committed successfully", "SUCCESS")

            except Exception as e:
                self.conn.rollback()
                raise MigrationError(f"Migration failed and was rolled back: {e}")

            # Step 11: Generate and save report
            report = self.generate_migration_report()
            report_path = f"migration_report_{'dryrun_' if self.dry_run else ''}{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            self.save_report(report, report_path)

            # Step 12: Print summary
            self.log("=" * 80)
            self.log("MIGRATION SUMMARY")
            self.log("=" * 80)
            self.log(f"Total Users: {report['total_users']}")
            self.log(f"Users by Role: {report['users_by_system_role']}")
            self.log(f"Users by Status: {report['users_by_status']}")
            self.log(f"Total Companies: {report['total_companies']}")
            self.log("=" * 80)

            if not self.dry_run:
                self.log("MIGRATION COMPLETED SUCCESSFULLY", "SUCCESS")
                self.log(f"Backup saved to: {self.backup_path}")
            else:
                self.log("DRY RUN COMPLETED - No changes made", "INFO")

            return True

        except MigrationError as e:
            self.log(f"MIGRATION FAILED: {e}", "ERROR")
            if self.backup_path:
                self.log(f"Database backup available at: {self.backup_path}", "INFO")
            return False

        except Exception as e:
            self.log(f"UNEXPECTED ERROR: {e}", "ERROR")
            import traceback
            traceback.print_exc()
            return False

        finally:
            self.disconnect()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Migrate AI Readiness database to support user management system"
    )
    parser.add_argument(
        '--db',
        default='ai_readiness.db',
        help='Path to database file (default: ai_readiness.db)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Run migration without committing changes (for testing)'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Skip confirmation prompt'
    )

    args = parser.parse_args()

    # Confirm before proceeding (unless --force)
    if not args.force and not args.dry_run:
        print("\n" + "=" * 80)
        print("WARNING: This will modify your database schema")
        print(f"Database: {args.db}")
        print("A backup will be created automatically")
        print("=" * 80)
        response = input("\nProceed with migration? (yes/no): ").strip().lower()
        if response != 'yes':
            print("Migration cancelled")
            sys.exit(0)

    # Run migration
    migration = UserManagementMigration(args.db, dry_run=args.dry_run)
    success = migration.run()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

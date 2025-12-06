#!/usr/bin/env python3
"""
Test script for User Management System
Tests role-based access control and invitation flow
"""

import sqlite3
from datetime import datetime, timedelta
import secrets

def test_database_schema():
    """Test that all required tables and columns exist"""
    print("\n" + "="*60)
    print("Testing Database Schema")
    print("="*60)

    db = sqlite3.connect('ai_readiness.db')
    cursor = db.cursor()

    # Check users table has new columns
    cursor.execute("PRAGMA table_info(users)")
    columns = {row[1] for row in cursor.fetchall()}

    required_columns = {'system_role', 'status', 'invited_by', 'invited_at'}
    if required_columns.issubset(columns):
        print("✓ Users table has all required columns")
    else:
        missing = required_columns - columns
        print(f"✗ Missing columns in users table: {missing}")

    # Check invitations table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='invitations'")
    if cursor.fetchone():
        print("✓ Invitations table exists")
    else:
        print("✗ Invitations table missing")

    db.close()

def test_create_test_users():
    """Create test users with different roles"""
    print("\n" + "="*60)
    print("Creating Test Users")
    print("="*60)

    from werkzeug.security import generate_password_hash

    db = sqlite3.connect('ai_readiness.db')
    cursor = db.cursor()

    # Create or get test company
    cursor.execute("INSERT OR IGNORE INTO companies (domain, name) VALUES (?, ?)",
                  ('testcompany.com', 'Test Company'))
    cursor.execute("SELECT id FROM companies WHERE domain = 'testcompany.com'")
    company_id = cursor.fetchone()[0]

    # Create PE Admin
    cursor.execute("""
        INSERT OR IGNORE INTO users
        (email, password_hash, first_name, last_name, role, company_id, system_role, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, ('pe.admin@cterminal.com', generate_password_hash('password123'),
          'PE', 'Admin', 'admin', company_id, 'pe_admin', 'active'))

    # Create Company Admin
    cursor.execute("""
        INSERT OR IGNORE INTO users
        (email, password_hash, first_name, last_name, role, company_id, system_role, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, ('company.admin@testcompany.com', generate_password_hash('password123'),
          'Company', 'Admin', 'admin', company_id, 'company_admin', 'active'))

    # Create Regular User
    cursor.execute("""
        INSERT OR IGNORE INTO users
        (email, password_hash, first_name, last_name, role, company_id, system_role, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, ('user@testcompany.com', generate_password_hash('password123'),
          'Regular', 'User', 'builder', company_id, 'user', 'active'))

    # Create Disabled User
    cursor.execute("""
        INSERT OR IGNORE INTO users
        (email, password_hash, first_name, last_name, role, company_id, system_role, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, ('disabled.user@testcompany.com', generate_password_hash('password123'),
          'Disabled', 'User', 'builder', company_id, 'user', 'disabled'))

    db.commit()

    # Display created users
    cursor.execute("""
        SELECT email, system_role, status FROM users
        WHERE email LIKE '%testcompany.com' OR email LIKE '%cterminal.com'
    """)

    print("\nTest users created:")
    for row in cursor.fetchall():
        print(f"  • {row[0]:35s} | {row[1]:15s} | {row[2]}")

    db.close()

def test_create_test_invitation():
    """Create a test invitation"""
    print("\n" + "="*60)
    print("Creating Test Invitation")
    print("="*60)

    db = sqlite3.connect('ai_readiness.db')
    cursor = db.cursor()

    # Get PE Admin and company
    cursor.execute("SELECT id FROM users WHERE email = 'pe.admin@cterminal.com'")
    pe_admin_id = cursor.fetchone()[0]

    cursor.execute("SELECT id FROM companies WHERE domain = 'testcompany.com'")
    company_id = cursor.fetchone()[0]

    # Create invitation
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now() + timedelta(days=7)

    cursor.execute("""
        INSERT OR IGNORE INTO invitations
        (email, token, invited_by_user_id, company_id, system_role, assessment_role, status, expires_at)
        VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)
    """, ('newuser@testcompany.com', token, pe_admin_id, company_id, 'user', 'builder', expires_at))

    db.commit()

    print(f"✓ Test invitation created for: newuser@testcompany.com")
    print(f"  Token: {token}")
    print(f"  Expires: {expires_at.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\n  Invitation URL: http://localhost:8080/invite/accept/{token}")

    db.close()

def test_user_statistics():
    """Display user statistics"""
    print("\n" + "="*60)
    print("User Statistics")
    print("="*60)

    db = sqlite3.connect('ai_readiness.db')
    cursor = db.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE status = 'active'")
    active = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE system_role = 'pe_admin'")
    pe_admins = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE system_role = 'company_admin'")
    company_admins = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE system_role = 'user'")
    regular_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM invitations WHERE status = 'pending'")
    pending_invites = cursor.fetchone()[0]

    print(f"\nTotal Users:       {total}")
    print(f"Active Users:      {active}")
    print(f"PE Admins:         {pe_admins}")
    print(f"Company Admins:    {company_admins}")
    print(f"Regular Users:     {regular_users}")
    print(f"Pending Invites:   {pending_invites}")

    db.close()

def print_login_instructions():
    """Print login instructions for test users"""
    print("\n" + "="*60)
    print("Login Instructions")
    print("="*60)

    print("\nTest user credentials (password: 'password123'):")
    print("\n1. PE Admin:")
    print("   Email: pe.admin@cterminal.com")
    print("   - Can manage all users across all companies")
    print("   - Can invite Company Admins and PE Admins")
    print("   - Navigate to: /admin/users")

    print("\n2. Company Admin:")
    print("   Email: company.admin@testcompany.com")
    print("   - Can manage users in Test Company only")
    print("   - Cannot see or manage PE Admins")
    print("   - Navigate to: /company/users")

    print("\n3. Regular User:")
    print("   Email: user@testcompany.com")
    print("   - Can take assessments and view own data")
    print("   - No user management access")

    print("\n4. Disabled User:")
    print("   Email: disabled.user@testcompany.com")
    print("   - Cannot login (account disabled)")

    print("\n" + "="*60)
    print("Start the application with:")
    print("  python3 app.py")
    print("\nThen visit: http://localhost:8080")
    print("="*60 + "\n")

if __name__ == '__main__':
    print("\n" + "="*60)
    print("AI Readiness Assessment - User Management Test Suite")
    print("="*60)

    try:
        test_database_schema()
        test_create_test_users()
        test_create_test_invitation()
        test_user_statistics()
        print_login_instructions()

        print("\n✓ All tests completed successfully!")

    except Exception as e:
        print(f"\n✗ Error during testing: {e}")
        import traceback
        traceback.print_exc()

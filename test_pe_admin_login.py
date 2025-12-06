#!/usr/bin/env python3
"""
Test PE Admin Login and Dashboard Access
Verifies that the None value fix allows PE admin to access dashboard
"""

import requests
from requests.exceptions import RequestException

BASE_URL = 'http://127.0.0.1:8080'

def test_pe_admin_login():
    """Test PE admin login and dashboard access"""
    print("=" * 60)
    print("TESTING PE ADMIN LOGIN")
    print("=" * 60)

    # Create session
    session = requests.Session()

    # Step 1: Login as PE admin
    print("\n[1] Attempting login as pe.admin@cterminal.com...")
    login_data = {
        'email': 'pe.admin@cterminal.com',
        'password': 'password123'
    }

    try:
        response = session.post(f'{BASE_URL}/login', data=login_data, allow_redirects=False)
        print(f"    Status: {response.status_code}")

        if response.status_code == 302:
            print("    ✓ Login successful (redirect to dashboard)")
        else:
            print(f"    ✗ Login failed: {response.status_code}")
            print(f"    Response: {response.text[:200]}")
            return False

    except RequestException as e:
        print(f"    ✗ Request failed: {e}")
        return False

    # Step 2: Access dashboard
    print("\n[2] Accessing dashboard...")
    try:
        response = session.get(f'{BASE_URL}/dashboard')
        print(f"    Status: {response.status_code}")

        if response.status_code == 200:
            print("    ✓ Dashboard loaded successfully")

            # Check for error indicators in response
            if 'TypeError' in response.text or 'NoneType' in response.text:
                print("    ✗ Dashboard contains error messages")
                return False
            else:
                print("    ✓ No errors detected in dashboard")
                return True
        else:
            print(f"    ✗ Dashboard failed to load: {response.status_code}")
            if response.status_code == 500:
                print("    Server error - the fix may not be working")
                # Print error details if available
                if 'Traceback' in response.text:
                    lines = response.text.split('\n')
                    for i, line in enumerate(lines):
                        if 'TypeError' in line:
                            print(f"\n    Error found at line {i}:")
                            print(f"    {line}")
            return False

    except RequestException as e:
        print(f"    ✗ Request failed: {e}")
        return False

if __name__ == '__main__':
    success = test_pe_admin_login()

    print("\n" + "=" * 60)
    if success:
        print("✅ TEST PASSED - PE admin login is working")
    else:
        print("❌ TEST FAILED - PE admin login still has issues")
    print("=" * 60)

    exit(0 if success else 1)

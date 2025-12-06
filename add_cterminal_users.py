"""
Add CTerminal PE Admin users and portfolio companies for testing
"""

import sqlite3
from werkzeug.security import generate_password_hash

DATABASE = 'ai_readiness.db'

def add_cterminal_users():
    """Add CTerminal users and portfolio companies"""
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    # CTerminal parent company and subdomains
    companies = [
        ('cterminal.com', 'CTerminal Partners'),
        ('acmecorp.cterminal.com', 'Acme Corporation'),
        ('techstartup.cterminal.com', 'Tech Startup Inc'),
        ('manufacturing.cterminal.com', 'Manufacturing Co'),
    ]

    company_ids = {}
    for domain, name in companies:
        cursor.execute('INSERT OR IGNORE INTO companies (domain, name) VALUES (?, ?)',
                      (domain, name))
        cursor.execute('SELECT id FROM companies WHERE domain = ?', (domain,))
        company_ids[domain] = cursor.fetchone()[0]

    # CTerminal users
    users = [
        # Main PE admins at cterminal.com
        ('sarah.admin@cterminal.com', 'Sarah', 'Chen', 'admin', 'cterminal.com', False),
        ('michael.pe@cterminal.com', 'Michael', 'Rodriguez', 'manager', 'cterminal.com', False),

        # Portfolio company users (subdomains)
        ('john.builder@acmecorp.cterminal.com', 'John', 'Doe', 'builder', 'acmecorp.cterminal.com', False),
        ('jane.analyst@acmecorp.cterminal.com', 'Jane', 'Smith', 'business_user', 'acmecorp.cterminal.com', False),

        ('alice.eng@techstartup.cterminal.com', 'Alice', 'Johnson', 'builder', 'techstartup.cterminal.com', False),
        ('bob.ops@techstartup.cterminal.com', 'Bob', 'Wilson', 'business_user', 'techstartup.cterminal.com', False),

        ('carlos.manager@manufacturing.cterminal.com', 'Carlos', 'Garcia', 'manager', 'manufacturing.cterminal.com', False),
        ('diana.builder@manufacturing.cterminal.com', 'Diana', 'Lee', 'builder', 'manufacturing.cterminal.com', False),
    ]

    password_hash = generate_password_hash('password123')

    for email, first, last, role, domain, is_admin in users:
        company_id = company_ids[domain]
        cursor.execute('''
            INSERT OR IGNORE INTO users (email, password_hash, first_name, last_name, role, company_id, is_pe_admin)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (email, password_hash, first, last, role, company_id, is_admin))

    db.commit()
    db.close()

    print("CTerminal users added successfully!")
    print("\nCTerminal PE Admin Logins:")
    print("  Email: sarah.admin@cterminal.com")
    print("  Password: password123")
    print("  (Will automatically get PE admin access)")
    print("\n  Email: michael.pe@cterminal.com")
    print("  Password: password123")
    print("\nPortfolio Company Users:")
    print("  Acme Corp: john.builder@acmecorp.cterminal.com / password123")
    print("  Tech Startup: alice.eng@techstartup.cterminal.com / password123")
    print("  Manufacturing: carlos.manager@manufacturing.cterminal.com / password123")
    print("\nAll users have password: password123")
    print("\nLog in with any @cterminal.com email to see subdomain grouping in Admin view!")

if __name__ == '__main__':
    add_cterminal_users()

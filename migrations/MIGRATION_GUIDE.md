# User Management System Migration Guide

**Version:** 3.0
**Date:** 2025-11-30
**Database:** SQLite (ai_readiness.db)

## Overview

This migration introduces a comprehensive user management system with three-tier role hierarchy (PE Admin, Company Admin, Regular Users), invitation system, and audit logging capabilities.

## Table of Contents

1. [What's New](#whats-new)
2. [Schema Changes](#schema-changes)
3. [Migration Process](#migration-process)
4. [Rollback Strategy](#rollback-strategy)
5. [Edge Cases & Considerations](#edge-cases--considerations)
6. [Testing & Validation](#testing--validation)
7. [Application Code Changes](#application-code-changes)

---

## What's New

### Enhanced Role System

**Previous System:**
- Single `role` column: 'builder', 'business_user', 'manager', 'admin'
- PE Admin determined by `is_pe_admin` flag or email domain (cterminal.com)

**New System:**
- **`system_role`** (authorization level):
  - `pe_admin` - Can manage all companies, all users, other PE admins
  - `company_admin` - Can manage users within their own company only
  - `user` - Regular user with no management capabilities

- **`role`** (assessment role) - Unchanged:
  - `builder`, `business_user`, `manager`, `admin`

### User Status Management

- **`active`** - User can login and use the system
- **`inactive`** - User cannot login, but account preserved (soft delete)
- **`disabled`** - User account locked by admin

### Invitation System

- Secure token-based invitations
- Expiration tracking (default 7 days)
- Status tracking (pending, accepted, expired, revoked)
- Links invitations to inviter for audit trail

### Audit Logging

- All administrative actions logged
- Tracks who made changes, when, and what changed
- Supports compliance and debugging

---

## Schema Changes

### 1. Users Table - New Columns

| Column Name | Type | Description | Default |
|-------------|------|-------------|---------|
| `system_role` | TEXT | Authorization level (pe_admin, company_admin, user) | 'user' |
| `status` | TEXT | Account status (active, inactive, disabled) | 'active' |
| `invited_by` | INTEGER | User ID who invited this user | NULL |
| `invited_at` | TIMESTAMP | When invitation was sent | NULL |
| `last_login_at` | TIMESTAMP | Last successful login | NULL |
| `locked_until` | TIMESTAMP | Account lock expiration | NULL |
| `failed_login_attempts` | INTEGER | Failed login counter | 0 |

**Constraints:**
- `system_role CHECK(system_role IN ('pe_admin', 'company_admin', 'user'))`
- `status CHECK(status IN ('active', 'inactive', 'disabled'))`
- `invited_by REFERENCES users(id)`

### 2. New Table: invitations

```sql
CREATE TABLE invitations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL,
    token TEXT UNIQUE NOT NULL,
    invited_by_user_id INTEGER NOT NULL,
    company_id INTEGER NOT NULL,

    -- Role assignments
    system_role TEXT NOT NULL,
    assessment_role TEXT,

    -- Status tracking
    status TEXT DEFAULT 'pending',

    -- Timestamps
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    accepted_at TIMESTAMP,
    revoked_at TIMESTAMP,
    revoked_by_user_id INTEGER,

    -- Metadata
    invitation_message TEXT,

    -- Foreign keys
    FOREIGN KEY (invited_by_user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    FOREIGN KEY (revoked_by_user_id) REFERENCES users(id) ON DELETE SET NULL
);
```

### 3. New Table: user_management_audit_log

Tracks all administrative actions for compliance and debugging.

```sql
CREATE TABLE user_management_audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_user_id INTEGER,
    target_user_id INTEGER,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id INTEGER,
    old_value TEXT,
    new_value TEXT,
    ip_address TEXT,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (actor_user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (target_user_id) REFERENCES users(id) ON DELETE SET NULL
);
```

### 4. Companies Table - New Columns

| Column Name | Type | Description | Default |
|-------------|------|-------------|---------|
| `status` | TEXT | Company status (active, inactive, suspended) | 'active' |
| `max_users` | INTEGER | Maximum users allowed | 100 |
| `subscription_tier` | TEXT | Subscription level | 'standard' |

### 5. New Views

- **`v_active_users`** - Active users with full details
- **`v_pending_invitations`** - Pending invitations with computed expiration
- **`v_user_hierarchy`** - Recursive view showing who invited whom

### 6. New Indexes

**Performance Indexes:**
- `idx_users_system_role` - Fast role-based queries
- `idx_users_status` - Fast status filtering
- `idx_users_invited_by` - Invitation hierarchy queries
- `idx_invitations_token` - Fast token lookup
- `idx_invitations_status` - Pending invitation queries
- `idx_audit_action` - Audit log filtering

### 7. Triggers

- **`trg_expire_invitations`** - Auto-expire old invitations
- **`trg_prevent_accepted_invitation_changes`** - Prevent modifying accepted invitations
- **`trg_log_user_status_change`** - Auto-log status changes
- **`trg_log_user_role_change`** - Auto-log role changes
- **`trg_disable_users_on_company_suspend`** - Cascade company suspension

---

## Migration Process

### Prerequisites

1. **Backup your database** (automatic but verify)
2. **Python 3.7+** installed
3. **SQLite 3.35.0+** recommended (for better ALTER TABLE support)
4. **Stop all application services** accessing the database

### Step 1: Dry Run (Recommended)

Test the migration without committing changes:

```bash
cd /Users/chadbernick/AI/AI_readiness/migrations
python3 migrate_user_management.py --dry-run
```

Review the output and `migration_report_dryrun_*.json` file.

### Step 2: Production Migration

```bash
python3 migrate_user_management.py --db ../ai_readiness.db
```

You'll be prompted to confirm. The script will:
1. Validate prerequisites
2. Create automatic backup (`ai_readiness.db.backup_YYYYMMDD_HHMMSS`)
3. Execute schema changes
4. Migrate existing data
5. Validate results
6. Generate migration report

### Step 3: Verify Migration

```bash
# Check database structure
sqlite3 ../ai_readiness.db "PRAGMA table_info(users);"
sqlite3 ../ai_readiness.db "SELECT COUNT(*) FROM invitations;"

# Run validation script (see Testing section)
python3 validate_migration.py
```

### Expected Migration Results

**Existing Users:**
- Users with `is_pe_admin = 1` → `system_role = 'pe_admin'`
- All other users → `system_role = 'user'`
- All users → `status = 'active'`
- `invited_by` and `invited_at` remain NULL (organic users)

**Existing Companies:**
- All companies → `status = 'active'`
- All companies → `subscription_tier = 'standard'`
- All companies → `max_users = 100`

---

## Rollback Strategy

### Automatic Rollback

If migration fails during execution, the script automatically rolls back all changes.

### Manual Rollback - Option 1: Restore from Backup

```bash
# Find backup file
ls -lt ai_readiness.db.backup_*

# Stop application
# Restore backup
cp ai_readiness.db.backup_YYYYMMDD_HHMMSS ai_readiness.db

# Restart application
```

### Manual Rollback - Option 2: Execute Rollback Script

```bash
cd /Users/chadbernick/AI/AI_readiness/migrations

# Review rollback script first
cat rollback_user_management.sql

# Execute rollback (WARNING: Loses invitation data)
sqlite3 ../ai_readiness.db < rollback_user_management.sql
```

**⚠️ WARNING:** Rollback script will:
- Delete ALL invitation data
- Delete ALL audit log entries
- Remove new user management columns
- Restore original schema

**Data Loss:** Any invitations created after migration will be permanently lost.

---

## Edge Cases & Considerations

### 1. What happens to assessments when user is disabled?

**Current Behavior:**
- Assessments remain in database (foreign key `user_id` still valid)
- Disabled users cannot login to submit new assessments
- Historical assessment data preserved for reporting

**Recommendation:**
- Keep assessments for audit/compliance purposes
- Filter out disabled users in reporting dashboards
- Consider adding "include disabled users" toggle in admin reports

**Application Code Example:**
```python
# Exclude disabled users from active reports
active_assessments = db.execute("""
    SELECT a.* FROM assessments a
    JOIN users u ON a.user_id = u.id
    WHERE u.status = 'active'
""")
```

### 2. Can disabled users be re-enabled?

**Yes** - By design, disabled is a status that can be changed:

```sql
-- Re-enable user
UPDATE users
SET status = 'active',
    failed_login_attempts = 0,
    locked_until = NULL
WHERE id = ?;
```

**Workflow:**
1. PE Admin or Company Admin changes status to 'active'
2. User receives email notification (implement in app)
3. User can login immediately
4. Audit log automatically records status change

### 3. What if invitation token is used twice?

**Protected by Database Constraints:**

1. **Token Uniqueness:** `token TEXT UNIQUE NOT NULL`
2. **Trigger Protection:** `trg_prevent_accepted_invitation_changes`
3. **Application Logic:** Check invitation status before accepting

```python
def accept_invitation(token):
    invitation = db.execute(
        "SELECT * FROM invitations WHERE token = ? AND status = 'pending'",
        (token,)
    ).fetchone()

    if not invitation:
        raise InvalidInvitation("Invalid or already used token")

    if invitation['expires_at'] < datetime.now():
        db.execute("UPDATE invitations SET status = 'expired' WHERE id = ?",
                   (invitation['id'],))
        raise ExpiredInvitation("This invitation has expired")

    # Proceed with user creation...
```

### 4. What if company is deleted?

**Cascade Behavior:**

```sql
FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
```

**When company is deleted:**
- All invitations for that company → DELETED (CASCADE)
- All users for that company → **ISSUE** - Current FK doesn't have ON DELETE

**Recommendation - Update users FK:**

```sql
-- Safer approach: Prevent company deletion if users exist
ALTER TABLE users DROP CONSTRAINT fk_company;
ALTER TABLE users ADD CONSTRAINT fk_company
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE RESTRICT;
```

**OR implement soft delete:**

```python
def delete_company(company_id):
    # Check for active users
    user_count = db.execute(
        "SELECT COUNT(*) FROM users WHERE company_id = ? AND status = 'active'",
        (company_id,)
    ).fetchone()[0]

    if user_count > 0:
        raise ValidationError(f"Cannot delete company with {user_count} active users")

    # Soft delete company
    db.execute(
        "UPDATE companies SET status = 'inactive' WHERE id = ?",
        (company_id,)
    )
```

### 5. Invitations for existing email addresses

**Scenario:** Admin invites someone already registered

**Application Logic:**

```python
def create_invitation(email, system_role, company_id, invited_by_user_id):
    # Check if user already exists
    existing_user = db.execute(
        "SELECT * FROM users WHERE LOWER(email) = LOWER(?)",
        (email,)
    ).fetchone()

    if existing_user:
        if existing_user['company_id'] == company_id:
            raise ValidationError("User already exists in this company")
        else:
            # Option 1: Don't allow (strict)
            raise ValidationError("Email already registered with another company")

            # Option 2: Allow multi-company users (requires schema change)
            # Create user-company association table

    # Proceed with invitation...
```

### 6. PE Admin leaving/being deleted

**Scenario:** Last PE admin is disabled or deleted

**Prevention:**

```python
def disable_user(user_id):
    user = get_user(user_id)

    if user['system_role'] == 'pe_admin':
        # Count active PE admins
        pe_admin_count = db.execute(
            "SELECT COUNT(*) FROM users WHERE system_role = 'pe_admin' AND status = 'active'"
        ).fetchone()[0]

        if pe_admin_count <= 1:
            raise ValidationError("Cannot disable the last PE admin")

    db.execute("UPDATE users SET status = 'disabled' WHERE id = ?", (user_id,))
```

### 7. Company Admin permissions

**Authorization Rules:**

```python
def can_manage_user(admin_user, target_user):
    """Check if admin_user can manage target_user"""

    # PE admins can manage anyone
    if admin_user['system_role'] == 'pe_admin':
        return True

    # Company admins can only manage users in their company
    if admin_user['system_role'] == 'company_admin':
        if target_user['company_id'] != admin_user['company_id']:
            return False

        # Company admins cannot manage other company admins or PE admins
        if target_user['system_role'] in ['pe_admin', 'company_admin']:
            return False

        return True

    # Regular users cannot manage anyone
    return False
```

---

## Testing & Validation

### Validation Script

See `validate_migration.py` for automated tests.

### Manual Testing Checklist

**Pre-Migration:**
- [ ] Backup database exists
- [ ] Count existing users: `SELECT COUNT(*) FROM users;`
- [ ] Count PE admins: `SELECT COUNT(*) FROM users WHERE is_pe_admin = 1;`
- [ ] List all companies: `SELECT * FROM companies;`

**Post-Migration:**
- [ ] User count unchanged
- [ ] All PE admins have `system_role = 'pe_admin'`
- [ ] All users have `status = 'active'`
- [ ] All companies have `status = 'active'`
- [ ] Invitations table exists and is empty
- [ ] Audit log table exists
- [ ] All triggers created
- [ ] All indexes created
- [ ] No foreign key violations: `PRAGMA foreign_key_check;`

**Functional Testing:**
- [ ] Existing users can login
- [ ] PE admins can access admin panel
- [ ] User roles preserved (builder/business_user/manager)
- [ ] Assessments still linked to users
- [ ] Company associations intact

### Sample Validation Queries

```sql
-- Check migration completeness
SELECT COUNT(*) as total_users,
       SUM(CASE WHEN system_role IS NULL THEN 1 ELSE 0 END) as null_system_role,
       SUM(CASE WHEN status IS NULL THEN 1 ELSE 0 END) as null_status
FROM users;

-- Verify PE admin migration
SELECT u.email, u.is_pe_admin, u.system_role
FROM users u
WHERE u.is_pe_admin = 1 OR u.system_role = 'pe_admin';

-- Check for data integrity issues
SELECT u.id, u.email, u.company_id, c.id as company_exists
FROM users u
LEFT JOIN companies c ON u.company_id = c.id
WHERE c.id IS NULL;

-- Verify indexes
SELECT name FROM sqlite_master
WHERE type = 'index'
AND name LIKE 'idx_users%' OR name LIKE 'idx_invitations%';

-- Test views
SELECT COUNT(*) FROM v_active_users;
SELECT COUNT(*) FROM v_pending_invitations;
```

---

## Application Code Changes

### Required Changes

#### 1. Update Authentication Logic

**Before:**
```python
def is_pe_admin(user):
    return user['is_pe_admin'] == 1 or user['email'].endswith('@cterminal.com')
```

**After:**
```python
def is_pe_admin(user):
    return user['system_role'] == 'pe_admin'

def is_company_admin(user):
    return user['system_role'] == 'company_admin'

def can_manage_users(user):
    return user['system_role'] in ['pe_admin', 'company_admin']
```

#### 2. Update User Queries

**Before:**
```python
users = db.execute("SELECT * FROM users WHERE company_id = ?", (company_id,))
```

**After:**
```python
# Only active users
users = db.execute(
    "SELECT * FROM users WHERE company_id = ? AND status = 'active'",
    (company_id,)
)

# Use view for cleaner queries
users = db.execute(
    "SELECT * FROM v_active_users WHERE company_id = ?",
    (company_id,)
)
```

#### 3. Add Invitation Workflow

```python
import secrets
from datetime import datetime, timedelta

def create_invitation(inviter_user_id, email, company_id, system_role, assessment_role=None):
    """Create a new user invitation"""

    # Generate secure token
    token = secrets.token_urlsafe(32)

    # Set expiration (7 days from now)
    expires_at = datetime.now() + timedelta(days=7)

    # Insert invitation
    cursor = db.execute("""
        INSERT INTO invitations (
            email, token, invited_by_user_id, company_id,
            system_role, assessment_role, expires_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (email, token, inviter_user_id, company_id, system_role, assessment_role, expires_at))

    invitation_id = cursor.lastrowid

    # Send invitation email
    send_invitation_email(email, token)

    return invitation_id, token

def accept_invitation(token, password):
    """Accept an invitation and create user account"""

    invitation = db.execute("""
        SELECT * FROM invitations
        WHERE token = ? AND status = 'pending'
    """, (token,)).fetchone()

    if not invitation:
        raise ValueError("Invalid or expired invitation")

    if invitation['expires_at'] < datetime.now():
        db.execute("UPDATE invitations SET status = 'expired' WHERE id = ?",
                   (invitation['id'],))
        raise ValueError("Invitation has expired")

    # Create user
    cursor = db.execute("""
        INSERT INTO users (
            email, password_hash, company_id,
            system_role, role, status,
            invited_by, invited_at
        ) VALUES (?, ?, ?, ?, ?, 'active', ?, CURRENT_TIMESTAMP)
    """, (
        invitation['email'],
        hash_password(password),
        invitation['company_id'],
        invitation['system_role'],
        invitation['assessment_role'] or 'builder',
        invitation['invited_by_user_id']
    ))

    user_id = cursor.lastrowid

    # Mark invitation as accepted
    db.execute("""
        UPDATE invitations
        SET status = 'accepted', accepted_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (invitation['id'],))

    return user_id
```

#### 4. Add User Management Functions

```python
def disable_user(admin_user_id, target_user_id):
    """Disable a user account"""

    # Verify permission
    admin = get_user(admin_user_id)
    target = get_user(target_user_id)

    if not can_manage_user(admin, target):
        raise PermissionError("Insufficient permissions")

    # Disable user
    db.execute(
        "UPDATE users SET status = 'disabled' WHERE id = ?",
        (target_user_id,)
    )

    # Audit log is automatically created by trigger

def promote_to_company_admin(pe_admin_id, user_id):
    """Promote a user to company admin"""

    admin = get_user(pe_admin_id)
    if admin['system_role'] != 'pe_admin':
        raise PermissionError("Only PE admins can promote to company admin")

    user = get_user(user_id)

    db.execute(
        "UPDATE users SET system_role = 'company_admin' WHERE id = ?",
        (user_id,)
    )
```

### Optional Enhancements

#### Track Login History

```python
def record_login(user_id, ip_address=None):
    """Record successful login"""
    db.execute("""
        UPDATE users
        SET last_login_at = CURRENT_TIMESTAMP,
            failed_login_attempts = 0
        WHERE id = ?
    """, (user_id,))

def record_failed_login(email, ip_address=None):
    """Record failed login attempt"""
    db.execute("""
        UPDATE users
        SET failed_login_attempts = failed_login_attempts + 1
        WHERE email = ?
    """, (email,))

    # Check if should lock account (e.g., after 5 failures)
    user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if user and user['failed_login_attempts'] >= 5:
        lock_until = datetime.now() + timedelta(minutes=30)
        db.execute("""
            UPDATE users
            SET locked_until = ?,
                status = 'disabled'
            WHERE email = ?
        """, (lock_until, email))
```

#### Audit Log Helpers

```python
def log_user_action(actor_user_id, action, entity_type, entity_id, old_value=None, new_value=None, ip_address=None):
    """Manually log an administrative action"""
    db.execute("""
        INSERT INTO user_management_audit_log (
            actor_user_id, action, entity_type, entity_id,
            old_value, new_value, ip_address
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (actor_user_id, action, entity_type, entity_id, old_value, new_value, ip_address))

def get_user_audit_history(user_id, limit=50):
    """Get audit history for a user"""
    return db.execute("""
        SELECT * FROM user_management_audit_log
        WHERE target_user_id = ?
        ORDER BY created_at DESC
        LIMIT ?
    """, (user_id, limit)).fetchall()
```

---

## Performance Considerations

### Index Usage

**Before querying users by system_role:**
```sql
EXPLAIN QUERY PLAN SELECT * FROM users WHERE system_role = 'pe_admin';
-- Should show: USING INDEX idx_users_system_role
```

### View Performance

Views are convenient but can be slower for large datasets. For high-traffic queries, prefer direct table queries with indexes.

### Audit Log Cleanup

Consider periodic cleanup of old audit logs:

```sql
-- Delete audit logs older than 2 years
DELETE FROM user_management_audit_log
WHERE created_at < datetime('now', '-2 years');
```

---

## Security Best Practices

1. **Token Security:**
   - Use `secrets.token_urlsafe(32)` for invitation tokens
   - Never log or expose tokens in UI
   - Implement rate limiting on invitation acceptance

2. **Role Verification:**
   - Always check `system_role` before granting access
   - Don't rely solely on `is_pe_admin` flag (deprecated)
   - Implement server-side permission checks (never client-side only)

3. **Audit Logging:**
   - Log all sensitive operations
   - Include IP address and user agent when possible
   - Review audit logs regularly for suspicious activity

4. **Account Locking:**
   - Implement progressive delays after failed logins
   - Lock accounts after N failed attempts
   - Require admin intervention to unlock

---

## Troubleshooting

### Migration fails with "column already exists"

**Cause:** Migration was partially applied or run twice

**Solution:**
```bash
# Check current schema
sqlite3 ai_readiness.db "PRAGMA table_info(users);"

# If system_role exists, migration already applied
# Restore from backup or use rollback script
```

### Foreign key constraint failed

**Cause:** Data integrity issue (orphaned records)

**Solution:**
```bash
# Find violations
sqlite3 ai_readiness.db "PRAGMA foreign_key_check;"

# Fix manually before re-running migration
```

### Performance degradation after migration

**Cause:** Missing indexes or query plan changes

**Solution:**
```sql
-- Rebuild indexes
REINDEX;

-- Analyze tables for query optimizer
ANALYZE;

-- Check if indexes are being used
EXPLAIN QUERY PLAN SELECT * FROM users WHERE system_role = 'pe_admin';
```

---

## Support & Questions

For issues or questions:
1. Check migration report JSON for detailed logs
2. Review audit logs for recent changes
3. Verify backup integrity before rollback
4. Test in dry-run mode first

---

## Changelog

### Version 3.0 (2025-11-30)
- Initial user management system migration
- Added system_role, status columns to users
- Created invitations table
- Created audit log table
- Added triggers for data integrity
- Enhanced companies table

---

## Next Steps

After successful migration:

1. **Update Application Code** - Implement new authentication logic
2. **Create Admin UI** - Build user management interface
3. **Implement Invitation Flow** - Email templates and accept page
4. **Test Thoroughly** - Validate all user management operations
5. **Monitor Performance** - Check query performance with new indexes
6. **Plan Data Retention** - Setup audit log archival/cleanup
7. **Documentation** - Update user guides and admin documentation

---

**End of Migration Guide**

# User Management Migration - Quick Start

## Overview

This migration adds comprehensive user management capabilities to the AI Readiness Assessment tool.

## Files in This Directory

| File | Purpose |
|------|---------|
| `schema_update_user_management.sql` | SQL migration script with all schema changes |
| `migrate_user_management.py` | Python migration script with safety checks |
| `rollback_user_management.sql` | SQL script to rollback migration |
| `validate_migration.py` | Comprehensive validation tests |
| `MIGRATION_GUIDE.md` | Complete documentation and guide |
| `README.md` | This file - quick start guide |

## Quick Start

### 1. Test Migration (Dry Run)

**Always run dry-run first!**

```bash
cd /Users/chadbernick/AI/AI_readiness/migrations
python3 migrate_user_management.py --dry-run --db ../ai_readiness.db
```

This will:
- Validate prerequisites
- Simulate all changes
- Generate a report
- **NOT** commit any changes

### 2. Run Migration

```bash
python3 migrate_user_management.py --db ../ai_readiness.db
```

You'll be prompted to confirm. The script will:
- Create automatic backup
- Apply all schema changes
- Migrate existing data
- Validate results
- Generate migration report

### 3. Validate Migration

```bash
python3 validate_migration.py --db ../ai_readiness.db
```

This runs comprehensive tests to verify:
- All tables and columns created
- Data migrated correctly
- Indexes and views working
- Foreign key integrity
- Constraints enforced

### 4. Review Reports

Check generated JSON reports:
- `migration_report_YYYYMMDD_HHMMSS.json` - Migration details
- `validation_report_YYYYMMDD_HHMMSS.json` - Test results

## What Changes?

### Users Table - New Columns

- `system_role` - Authorization level (pe_admin, company_admin, user)
- `status` - Account status (active, inactive, disabled)
- `invited_by` - Who invited this user
- `invited_at` - When invitation was sent
- `last_login_at` - Last login timestamp
- `locked_until` - Account lock expiration
- `failed_login_attempts` - Failed login counter

### New Tables

- `invitations` - Invitation tracking system
- `user_management_audit_log` - Administrative action logging
- `schema_migrations` - Migration history

### New Views

- `v_active_users` - Active users with full details
- `v_pending_invitations` - Pending invitations
- `v_user_hierarchy` - Who invited whom

## Rollback

### Option 1: Restore from Backup (Recommended)

```bash
# Find backup
ls -lt ../ai_readiness.db.backup_*

# Restore
cp ../ai_readiness.db.backup_YYYYMMDD_HHMMSS ../ai_readiness.db
```

### Option 2: Execute Rollback Script

```bash
sqlite3 ../ai_readiness.db < rollback_user_management.sql
```

**Warning:** This deletes all invitation data and audit logs!

## Common Issues

### "Column already exists"

Migration was already applied. Check:
```bash
sqlite3 ../ai_readiness.db "PRAGMA table_info(users);"
```

If `system_role` exists, migration is already done.

### "Foreign key constraint failed"

Data integrity issue. Run:
```bash
sqlite3 ../ai_readiness.db "PRAGMA foreign_key_check;"
```

Fix orphaned records before migrating.

### Performance Degradation

Rebuild indexes:
```bash
sqlite3 ../ai_readiness.db "REINDEX; ANALYZE;"
```

## Data Migration Rules

| Old State | New State |
|-----------|-----------|
| `is_pe_admin = 1` | `system_role = 'pe_admin'` |
| `is_pe_admin = 0` | `system_role = 'user'` |
| All users | `status = 'active'` |
| All companies | `status = 'active'` |

## Next Steps After Migration

1. **Update Application Code**
   - Replace `is_pe_admin` checks with `system_role`
   - Implement invitation flow
   - Add user management UI

2. **Test Functionality**
   - Existing users can login
   - PE admins have correct permissions
   - Assessments still work

3. **Implement New Features**
   - Invitation system
   - User status management
   - Audit log viewing

## Support

For detailed documentation, see `MIGRATION_GUIDE.md`

## Safety Checklist

Before running migration:
- [ ] Backup database manually
- [ ] Run dry-run test
- [ ] Review dry-run report
- [ ] Stop application services
- [ ] Ensure no active database connections
- [ ] Have rollback plan ready

After migration:
- [ ] Run validation script
- [ ] Verify user counts
- [ ] Test user login
- [ ] Check PE admin access
- [ ] Verify assessments intact
- [ ] Review migration report

## Quick Commands

```bash
# Check database version
sqlite3 ../ai_readiness.db "SELECT sqlite_version();"

# Count users
sqlite3 ../ai_readiness.db "SELECT COUNT(*) FROM users;"

# Check PE admins
sqlite3 ../ai_readiness.db "SELECT email, system_role FROM users WHERE system_role = 'pe_admin';"

# View recent migrations
sqlite3 ../ai_readiness.db "SELECT * FROM schema_migrations ORDER BY applied_at DESC;"

# Check table structure
sqlite3 ../ai_readiness.db ".schema users"

# List all indexes
sqlite3 ../ai_readiness.db "SELECT name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%';"
```

## Emergency Contacts

If issues arise:
1. Check migration report JSON
2. Review validation results
3. Check backup integrity
4. Consult MIGRATION_GUIDE.md

---

**Last Updated:** 2025-11-30
**Migration Version:** 3.0

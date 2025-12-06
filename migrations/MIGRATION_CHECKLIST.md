# User Management Migration - Implementation Checklist

## Pre-Migration Tasks

### 1. Environment Preparation
- [ ] Python 3.7+ installed
- [ ] SQLite 3.35.0+ installed (check: `sqlite3 --version`)
- [ ] Database backup location identified
- [ ] Sufficient disk space (2x database size recommended)
- [ ] All application services can be stopped
- [ ] Maintenance window scheduled (if production)

### 2. Code Review
- [ ] Reviewed `schema_update_user_management.sql`
- [ ] Reviewed `migrate_user_management.py`
- [ ] Reviewed `MIGRATION_GUIDE.md`
- [ ] Understood rollback procedure
- [ ] Identified all application code changes needed

### 3. Testing Environment
- [ ] Set up test environment with copy of production data
- [ ] Can safely test migration on test database
- [ ] Have access to test database

## Migration Execution

### Phase 1: Dry Run (REQUIRED)

- [ ] Navigate to migrations directory
  ```bash
  cd /Users/chadbernick/AI/AI_readiness/migrations
  ```

- [ ] Run dry-run migration
  ```bash
  python3 migrate_user_management.py --dry-run --db ../ai_readiness.db
  ```

- [ ] Review console output for errors
- [ ] Check generated report: `migration_report_dryrun_*.json`
- [ ] Verify expected user counts
- [ ] Verify expected PE admin count
- [ ] No errors or warnings

**Do NOT proceed if dry-run fails!**

### Phase 2: Pre-Migration Snapshot

- [ ] Stop all application services
  ```bash
  # Example:
  # systemctl stop ai_readiness_app
  # pkill -f "app.py"
  ```

- [ ] Verify no active connections
  ```bash
  lsof | grep ai_readiness.db
  ```

- [ ] Create manual backup
  ```bash
  cp ai_readiness.db ai_readiness.db.manual_backup_$(date +%Y%m%d_%H%M%S)
  ```

- [ ] Document current state
  ```bash
  sqlite3 ai_readiness.db "SELECT COUNT(*) FROM users;" > pre_migration_counts.txt
  sqlite3 ai_readiness.db "SELECT COUNT(*) FROM companies;" >> pre_migration_counts.txt
  sqlite3 ai_readiness.db "SELECT COUNT(*) FROM assessments;" >> pre_migration_counts.txt
  ```

- [ ] Export current user list
  ```bash
  sqlite3 -header -csv ai_readiness.db "SELECT id, email, role, is_pe_admin, company_id FROM users;" > users_pre_migration.csv
  ```

### Phase 3: Production Migration

- [ ] Set maintenance mode (if applicable)

- [ ] Run migration
  ```bash
  python3 migrate_user_management.py --db ../ai_readiness.db
  ```

- [ ] Confirm when prompted

- [ ] Monitor console output

- [ ] Wait for "MIGRATION COMPLETED SUCCESSFULLY" message

- [ ] Note backup file location from output

- [ ] Check migration report: `migration_report_*.json`

**If migration fails:**
- [ ] Review error messages
- [ ] Check backup file exists
- [ ] Restore from backup if needed
- [ ] Contact support / review docs

### Phase 4: Post-Migration Validation

- [ ] Run validation script
  ```bash
  python3 validate_migration.py --db ../ai_readiness.db
  ```

- [ ] Verify all tests passed

- [ ] Check validation report: `validation_report_*.json`

- [ ] Verify data counts match
  ```bash
  sqlite3 ai_readiness.db "SELECT COUNT(*) FROM users;"
  sqlite3 ai_readiness.db "SELECT COUNT(*) FROM companies;"
  sqlite3 ai_readiness.db "SELECT COUNT(*) FROM assessments;"
  ```

- [ ] Check PE admin migration
  ```bash
  sqlite3 ai_readiness.db "SELECT email, is_pe_admin, system_role, status FROM users WHERE system_role = 'pe_admin';"
  ```

- [ ] Verify new tables exist
  ```bash
  sqlite3 ai_readiness.db ".tables"
  # Should see: invitations, user_management_audit_log, schema_migrations
  ```

- [ ] Check indexes created
  ```bash
  sqlite3 ai_readiness.db "SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%' ORDER BY name;"
  ```

- [ ] Verify views work
  ```bash
  sqlite3 ai_readiness.db "SELECT COUNT(*) FROM v_active_users;"
  sqlite3 ai_readiness.db "SELECT COUNT(*) FROM v_pending_invitations;"
  ```

## Application Code Updates

### Phase 5: Backend Code Changes

- [ ] Update authentication logic
  - [ ] Replace `is_pe_admin` checks with `system_role` checks
  - [ ] Add `is_company_admin()` function
  - [ ] Add `can_manage_users()` function

- [ ] Update user queries
  - [ ] Add status filtering (active users only)
  - [ ] Use views where appropriate
  - [ ] Update user list endpoints

- [ ] Implement invitation system
  - [ ] Create invitation endpoint
  - [ ] Generate secure tokens
  - [ ] Send invitation emails
  - [ ] Accept invitation endpoint
  - [ ] List pending invitations

- [ ] Implement user management
  - [ ] Disable/enable user endpoints
  - [ ] Change user role endpoint
  - [ ] Promote to company admin endpoint
  - [ ] View audit log endpoint

- [ ] Add security features
  - [ ] Track failed login attempts
  - [ ] Implement account locking
  - [ ] Update last_login_at on successful login
  - [ ] Log administrative actions

### Phase 6: Frontend Code Changes

- [ ] Update admin UI
  - [ ] Add user management dashboard
  - [ ] Show user status (active/inactive/disabled)
  - [ ] Show system_role badge
  - [ ] Add invite user button

- [ ] Create invitation flow
  - [ ] Invite user form
  - [ ] Pending invitations list
  - [ ] Accept invitation page
  - [ ] Resend invitation button

- [ ] Update user list views
  - [ ] Display system_role
  - [ ] Display status
  - [ ] Add action buttons (disable/enable)
  - [ ] Filter by status

- [ ] Add audit log viewer
  - [ ] Show recent actions
  - [ ] Filter by user/action
  - [ ] Export capability

### Phase 7: Testing

- [ ] Unit Tests
  - [ ] Test `is_pe_admin()` function
  - [ ] Test `is_company_admin()` function
  - [ ] Test `can_manage_user()` authorization
  - [ ] Test invitation creation
  - [ ] Test invitation acceptance
  - [ ] Test user status changes

- [ ] Integration Tests
  - [ ] PE admin can manage all users
  - [ ] Company admin can manage own company users
  - [ ] Company admin cannot manage other companies
  - [ ] Regular user cannot manage anyone
  - [ ] Disabled users cannot login
  - [ ] Expired invitations cannot be accepted
  - [ ] Account locks after N failed attempts

- [ ] Functional Testing
  - [ ] Existing users can login
  - [ ] PE admins see all companies
  - [ ] Company admins see only their company
  - [ ] User list shows correct statuses
  - [ ] Invitation email sent correctly
  - [ ] New user created on invitation acceptance
  - [ ] Audit log records actions

- [ ] Performance Testing
  - [ ] User list loads quickly
  - [ ] Invitation lookup is fast
  - [ ] Status filtering uses indexes
  - [ ] Audit log queries performant
  - [ ] No N+1 query issues

## Post-Deployment

### Phase 8: Monitoring

- [ ] Monitor application logs for errors
- [ ] Check database performance metrics
- [ ] Verify query execution plans
  ```bash
  # Example queries to check
  sqlite3 ai_readiness.db "EXPLAIN QUERY PLAN SELECT * FROM users WHERE system_role = 'pe_admin';"
  ```

- [ ] Monitor invitation acceptance rate
- [ ] Check audit log growth
- [ ] Verify no foreign key violations
  ```bash
  sqlite3 ai_readiness.db "PRAGMA foreign_key_check;"
  ```

### Phase 9: User Communication

- [ ] Notify existing PE admins of new features
- [ ] Document invitation process for admins
- [ ] Update user documentation
- [ ] Create admin guide for user management
- [ ] Announce new features to users

### Phase 10: Cleanup

- [ ] Archive migration reports
- [ ] Document any issues encountered
- [ ] Update runbooks with new procedures
- [ ] Remove deprecated code (after transition period)
  - [ ] Remove `is_pe_admin` checks (keep column for now)
  - [ ] Remove old authorization logic

- [ ] Plan for future enhancements
  - [ ] Multi-company user support?
  - [ ] RBAC (Role-Based Access Control)?
  - [ ] SSO integration?
  - [ ] Advanced audit logging?

## Rollback Procedure (If Needed)

### Emergency Rollback

- [ ] Stop application immediately
- [ ] Verify backup file exists
  ```bash
  ls -lh ai_readiness.db.backup_*
  ```

- [ ] Restore from backup
  ```bash
  cp ai_readiness.db.backup_YYYYMMDD_HHMMSS ai_readiness.db
  ```

- [ ] Verify restoration
  ```bash
  sqlite3 ai_readiness.db "PRAGMA integrity_check;"
  sqlite3 ai_readiness.db "SELECT COUNT(*) FROM users;"
  ```

- [ ] Restart application with old code

- [ ] Document rollback reason
- [ ] Plan remediation

### Planned Rollback

- [ ] Stop application
- [ ] Run rollback script
  ```bash
  sqlite3 ai_readiness.db < rollback_user_management.sql
  ```

- [ ] Verify schema reverted
  ```bash
  sqlite3 ai_readiness.db "PRAGMA table_info(users);"
  ```

- [ ] Restart application

## Success Criteria

Migration is considered successful when:

- [x] All validation tests pass
- [x] User count unchanged
- [x] All PE admins migrated correctly
- [x] No foreign key violations
- [x] All indexes created
- [x] All views queryable
- [x] Application starts without errors
- [x] Existing users can login
- [x] PE admins have correct permissions
- [x] Assessments still accessible
- [x] No performance degradation

## Documentation

- [ ] Migration executed by: _______________
- [ ] Migration date: _______________
- [ ] Migration start time: _______________
- [ ] Migration end time: _______________
- [ ] Backup location: _______________
- [ ] Migration report: _______________
- [ ] Validation report: _______________
- [ ] Issues encountered: _______________
- [ ] Resolution notes: _______________

## Support Contacts

- **Database Issues:** Review MIGRATION_GUIDE.md
- **Schema Questions:** See SCHEMA_SUMMARY.md
- **Validation Failures:** Check validation_report_*.json
- **Rollback Needed:** See rollback_user_management.sql

## Quick Reference Commands

```bash
# Check migration status
sqlite3 ai_readiness.db "SELECT * FROM schema_migrations;"

# Count users by role
sqlite3 ai_readiness.db "SELECT system_role, COUNT(*) FROM users GROUP BY system_role;"

# Count users by status
sqlite3 ai_readiness.db "SELECT status, COUNT(*) FROM users GROUP BY status;"

# View recent audit logs
sqlite3 ai_readiness.db "SELECT * FROM user_management_audit_log ORDER BY created_at DESC LIMIT 10;"

# Check pending invitations
sqlite3 ai_readiness.db "SELECT email, status, expires_at FROM invitations WHERE status = 'pending';"

# Database integrity check
sqlite3 ai_readiness.db "PRAGMA integrity_check; PRAGMA foreign_key_check;"

# Rebuild indexes (if performance issues)
sqlite3 ai_readiness.db "REINDEX; ANALYZE;"
```

---

**Version:** 3.0
**Last Updated:** 2025-11-30
**Status:** Ready for execution

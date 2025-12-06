# User Management Schema Summary

## Database Schema Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         AI Readiness Assessment Database                    │
│                              Version 3.0 Schema                              │
└─────────────────────────────────────────────────────────────────────────────┘


┌──────────────────────┐
│     companies        │
├──────────────────────┤
│ id (PK)              │◄──────────────────┐
│ domain (UNIQUE)      │                   │
│ name                 │                   │
│ created_at           │                   │
│ status               │ NEW               │
│ max_users            │ NEW               │
│ subscription_tier    │ NEW               │
└──────────────────────┘                   │
                                            │
                                            │ FK: company_id
                                            │
┌──────────────────────────────────────────┴──────────────────────────────────┐
│                              users                                          │
├─────────────────────────────────────────────────────────────────────────────┤
│ id (PK)                                                                     │
│ email (UNIQUE)                                                              │
│ password_hash                                                               │
│ first_name                                                                  │
│ last_name                                                                   │
│ role (assessment role: builder/business_user/manager/admin)                │
│ company_id (FK → companies.id)                                             │
│ is_pe_admin (DEPRECATED - use system_role)                                 │
│ created_at                                                                  │
│ theme                                                                       │
│─────────────────────────────────────────────────────────────────────────────│
│ NEW COLUMNS:                                                                │
│ system_role (pe_admin/company_admin/user) ◄─ Authorization level          │
│ status (active/inactive/disabled)         ◄─ Account status               │
│ invited_by (FK → users.id)                ◄─ Who invited this user         │
│ invited_at                                ◄─ When invited                   │
│ last_login_at                             ◄─ Security tracking             │
│ locked_until                              ◄─ Account locking               │
│ failed_login_attempts                     ◄─ Brute force protection        │
└─────────────────────────────────────────────────────────────────────────────┘
       │                                    ▲
       │                                    │
       │ FK: user_id                        │ FK: invited_by
       │                                    │
       │                                    │
       ▼                                    │
┌─────────────────────┐            ┌───────┴──────────────────────────────────┐
│   assessments       │            │          invitations                     │
├─────────────────────┤            ├──────────────────────────────────────────┤
│ id (PK)             │            │ id (PK)                                  │
│ user_id (FK)        │            │ email                                    │
│ company_id (FK)     │            │ token (UNIQUE)                           │
│ role_type           │            │ invited_by_user_id (FK → users.id)      │
│ assessment_month    │            │ company_id (FK → companies.id)          │
│ submitted_at        │            │ system_role                              │
└─────────────────────┘            │ assessment_role                          │
       │                            │ status (pending/accepted/expired/revoked)│
       │ FK: assessment_id          │ expires_at                               │
       ▼                            │ created_at                               │
┌─────────────────────┐            │ accepted_at                              │
│  category_scores    │            │ revoked_at                               │
├─────────────────────┤            │ revoked_by_user_id (FK → users.id)      │
│ id (PK)             │            │ invitation_message                       │
│ assessment_id (FK)  │            └──────────────────────────────────────────┘
│ category_name       │
│ score               │
│ weight              │            ┌──────────────────────────────────────────┐
│ evidence_text       │            │   user_management_audit_log              │
│ evidence_links      │            ├──────────────────────────────────────────┤
└─────────────────────┘            │ id (PK)                                  │
                                    │ actor_user_id (FK → users.id)           │
┌─────────────────────┐            │ target_user_id (FK → users.id)          │
│   oars_scores       │            │ action (status_change, role_change, etc)│
├─────────────────────┤            │ entity_type (user/invitation/company)   │
│ id (PK)             │            │ entity_id                                │
│ company_id (FK)     │            │ old_value (JSON)                         │
│ assessment_month    │            │ new_value (JSON)                         │
│ builder_avg         │            │ ip_address                               │
│ business_user_avg   │            │ user_agent                               │
│ manager_avg         │            │ created_at                               │
│ overall_oars        │            └──────────────────────────────────────────┘
│ computed_at         │
└─────────────────────┘            ┌──────────────────────────────────────────┐
                                    │      schema_migrations                   │
┌─────────────────────┐            ├──────────────────────────────────────────┤
│      teams          │            │ id (PK)                                  │
├─────────────────────┤            │ version (UNIQUE)                         │
│ id (PK)             │            │ description                              │
│ company_id (FK)     │            │ applied_at                               │
│ team_name           │            │ rollback_script                          │
└─────────────────────┘            │ status (applied/rolled_back)            │
       │                            └──────────────────────────────────────────┘
       │ FK: team_id
       ▼
┌─────────────────────┐
│    user_teams       │
├─────────────────────┤
│ user_id (FK, PK)    │
│ team_id (FK, PK)    │
└─────────────────────┘


═════════════════════════════════════════════════════════════════════════════
                              VIEWS (Read-Only)
═════════════════════════════════════════════════════════════════════════════

┌─────────────────────────────────────────┐
│        v_active_users                   │  ◄── Active users with company info
├─────────────────────────────────────────┤
│ SELECT u.*, c.name, c.domain,          │
│        inviter.email                    │
│ FROM users u                            │
│ JOIN companies c                        │
│ WHERE u.status = 'active'              │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│      v_pending_invitations              │  ◄── Pending invitations
├─────────────────────────────────────────┤
│ SELECT i.*, c.name, u.email,           │
│        CASE WHEN expires_at < NOW       │
│        THEN 'expired' ELSE 'pending'    │
│ FROM invitations i                      │
│ WHERE status = 'pending'                │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│       v_user_hierarchy                  │  ◄── Recursive invitation tree
├─────────────────────────────────────────┤
│ WITH RECURSIVE user_tree AS (           │
│   SELECT * FROM users                   │
│   WHERE system_role = 'pe_admin'        │
│   UNION ALL                             │
│   SELECT u.* FROM users u               │
│   JOIN user_tree ut ON u.invited_by     │
│ )                                        │
└─────────────────────────────────────────┘
```

## Role Hierarchy

```
┌─────────────────────────────────────────────────────────────────────┐
│                         System Role Hierarchy                       │
└─────────────────────────────────────────────────────────────────────┘

                        ┌─────────────────┐
                        │   PE Admin      │
                        │  (system_role)  │
                        └────────┬────────┘
                                 │
                ┌────────────────┼────────────────┐
                │                │                │
                ▼                ▼                ▼
         Can manage ALL    Can manage ALL   Can manage
          companies          users          other PE admins
                │                │                │
                └────────────────┼────────────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  Company Admin  │
                        │  (system_role)  │
                        └────────┬────────┘
                                 │
                ┌────────────────┼────────────────┐
                │                │                │
                ▼                ▼                ▼
         Can manage only   Can invite users   CANNOT manage
         their company     to their company   PE/Company admins
                │                │                │
                └────────────────┼────────────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  Regular User   │
                        │  (system_role)  │
                        └────────┬────────┘
                                 │
                                 ▼
                        Can take assessments
                        Cannot manage users


SEPARATE HIERARCHY: Assessment Roles (unchanged)
─────────────────────────────────────────────────

    ┌─────────┐       ┌──────────────┐      ┌─────────┐
    │ Builder │       │ Business User│      │ Manager │
    │  (role) │       │    (role)    │      │ (role)  │
    └─────────┘       └──────────────┘      └─────────┘
         │                    │                   │
         └────────────────────┼───────────────────┘
                              │
                              ▼
                    Assessment participants
                    (no management permissions)
```

## Key Indexes for Performance

```sql
-- Users table
CREATE INDEX idx_users_system_role ON users(system_role);
CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_users_invited_by ON users(invited_by);
CREATE INDEX idx_users_company ON users(company_id);
CREATE INDEX idx_users_email_lower ON users(LOWER(email));
CREATE INDEX idx_users_last_login ON users(last_login_at);

-- Invitations table
CREATE INDEX idx_invitations_email ON invitations(email);
CREATE INDEX idx_invitations_token ON invitations(token);
CREATE INDEX idx_invitations_status ON invitations(status);
CREATE INDEX idx_invitations_company ON invitations(company_id);
CREATE INDEX idx_invitations_inviter ON invitations(invited_by_user_id);
CREATE INDEX idx_invitations_expires ON invitations(expires_at);
CREATE INDEX idx_invitations_email_status ON invitations(email, status);

-- Audit log
CREATE INDEX idx_audit_actor ON user_management_audit_log(actor_user_id);
CREATE INDEX idx_audit_target ON user_management_audit_log(target_user_id);
CREATE INDEX idx_audit_action ON user_management_audit_log(action);
CREATE INDEX idx_audit_created ON user_management_audit_log(created_at);
CREATE INDEX idx_audit_entity ON user_management_audit_log(entity_type, entity_id);

-- Companies
CREATE INDEX idx_companies_status ON companies(status);
CREATE INDEX idx_companies_domain_lower ON companies(LOWER(domain));
```

## Triggers for Automatic Data Management

| Trigger Name | Event | Purpose |
|--------------|-------|---------|
| `trg_expire_invitations` | AFTER INSERT ON invitations | Auto-expire old invitations |
| `trg_prevent_accepted_invitation_changes` | BEFORE UPDATE ON invitations | Prevent modifying accepted invitations |
| `trg_log_user_status_change` | AFTER UPDATE ON users | Auto-log status changes to audit |
| `trg_log_user_role_change` | AFTER UPDATE ON users | Auto-log role changes to audit |
| `trg_disable_users_on_company_suspend` | AFTER UPDATE ON companies | Cascade company suspension to users |

## Constraints Summary

### Users Table

| Column | Constraint | Values |
|--------|-----------|--------|
| email | UNIQUE, NOT NULL | Valid email format |
| password_hash | NOT NULL | Hashed password |
| company_id | NOT NULL, FK | Valid company.id |
| role | CHECK | 'builder', 'business_user', 'manager', 'admin' |
| system_role | CHECK | 'pe_admin', 'company_admin', 'user' |
| status | CHECK | 'active', 'inactive', 'disabled' |
| theme | CHECK | 'light', 'dark' |
| invited_by | FK (nullable) | Valid users.id |

### Invitations Table

| Column | Constraint | Values |
|--------|-----------|--------|
| email | NOT NULL | Email to invite |
| token | UNIQUE, NOT NULL | Secure random token |
| invited_by_user_id | NOT NULL, FK | Valid users.id |
| company_id | NOT NULL, FK | Valid companies.id |
| system_role | NOT NULL, CHECK | 'pe_admin', 'company_admin', 'user' |
| assessment_role | CHECK (nullable) | 'builder', 'business_user', 'manager', 'admin' |
| status | CHECK | 'pending', 'accepted', 'expired', 'revoked' |
| expires_at | NOT NULL | Timestamp in future |

### Companies Table

| Column | Constraint | Values |
|--------|-----------|--------|
| domain | UNIQUE, NOT NULL | Email domain (e.g., 'company.com') |
| status | CHECK | 'active', 'inactive', 'suspended' |
| subscription_tier | CHECK | 'free', 'standard', 'premium', 'enterprise' |

## Foreign Key Relationships

```
users.company_id → companies.id
users.invited_by → users.id (self-referential)

invitations.invited_by_user_id → users.id (ON DELETE CASCADE)
invitations.company_id → companies.id (ON DELETE CASCADE)
invitations.revoked_by_user_id → users.id (ON DELETE SET NULL)

assessments.user_id → users.id
assessments.company_id → companies.id

category_scores.assessment_id → assessments.id

oars_scores.company_id → companies.id

teams.company_id → companies.id

user_teams.user_id → users.id
user_teams.team_id → teams.id

user_management_audit_log.actor_user_id → users.id (ON DELETE SET NULL)
user_management_audit_log.target_user_id → users.id (ON DELETE SET NULL)
```

## Data Migration Summary

| Source | Destination | Rule |
|--------|-------------|------|
| `is_pe_admin = 1` | `system_role = 'pe_admin'` | Direct mapping |
| `is_pe_admin = 0` | `system_role = 'user'` | Default for non-PE users |
| All existing users | `status = 'active'` | All users active by default |
| All existing users | `failed_login_attempts = 0` | Reset counters |
| All existing companies | `status = 'active'` | All companies active |
| All existing companies | `subscription_tier = 'standard'` | Default tier |
| All existing companies | `max_users = 100` | Default limit |

## Size Estimates

### Before Migration

| Table | Estimated Rows |
|-------|----------------|
| users | Varies by deployment |
| companies | Varies by deployment |
| assessments | Cumulative over time |

### After Migration (New Tables)

| Table | Initial Size | Growth Rate |
|-------|-------------|-------------|
| invitations | 0 rows | +N per invitation sent |
| user_management_audit_log | 0 rows | +1 per admin action |
| schema_migrations | 1 row | +1 per migration |

### Estimated Storage Impact

- **New Columns in users:** ~100 bytes per user
- **New Columns in companies:** ~50 bytes per company
- **invitations table:** ~300 bytes per invitation
- **audit_log table:** ~200 bytes per log entry
- **Indexes:** ~20% of table size

**Total estimated overhead:** < 1MB for typical deployment (< 1000 users)

## Performance Impact

### Query Performance

| Query Type | Before | After | Impact |
|------------|--------|-------|--------|
| Find PE admins | Full table scan | Index scan | 10-100x faster |
| Active users only | Full table scan | Index scan | 5-50x faster |
| Invitation lookup | N/A | Index on token | O(log n) |
| User hierarchy | N/A | Recursive CTE | Depends on depth |

### Write Performance

| Operation | Impact | Mitigation |
|-----------|--------|------------|
| User status change | +1 audit log write | Minimal (~5ms) |
| User role change | +1 audit log write | Minimal (~5ms) |
| New invitation | +1 row | Minimal (~3ms) |
| Accept invitation | +1 user, update invitation | Transactional |

## Security Enhancements

| Feature | Security Benefit |
|---------|-----------------|
| Account locking | Brute force protection |
| Failed login tracking | Identify attack patterns |
| Audit logging | Compliance and forensics |
| Status management | Quick user deactivation |
| Invitation expiration | Prevent stale invites |
| Unique tokens | Prevent replay attacks |

## Backward Compatibility

### Deprecated Fields

| Field | Status | Alternative |
|-------|--------|-------------|
| `is_pe_admin` | Deprecated (kept for compatibility) | Use `system_role = 'pe_admin'` |

### Application Code Migration

**Before:**
```python
if user['is_pe_admin']:
    # Grant admin access
```

**After:**
```python
if user['system_role'] == 'pe_admin':
    # Grant PE admin access
elif user['system_role'] == 'company_admin':
    # Grant company admin access
```

## Testing Coverage

| Test Category | Tests | Purpose |
|---------------|-------|---------|
| Schema | 15+ | Verify tables, columns, types |
| Indexes | 10+ | Verify index creation and usage |
| Data Migration | 10+ | Verify data transformed correctly |
| Integrity | 8+ | Verify foreign keys and constraints |
| Performance | 5+ | Verify query plans use indexes |
| Triggers | 5+ | Verify automatic actions work |
| Views | 3+ | Verify views return correct data |

**Total:** 50+ automated validation tests

## Rollback Considerations

### What is Preserved During Rollback

- Original user accounts
- Original company data
- All assessments
- All category scores
- All OARS scores
- Teams and user-team relationships

### What is Lost During Rollback

- All invitation data
- All audit log entries
- `system_role` distinctions (reverts to `is_pe_admin`)
- User status history
- Login attempt tracking
- Account lock states

### Rollback Time Estimate

- **Small DB** (< 1000 users): ~5 seconds
- **Medium DB** (< 10,000 users): ~30 seconds
- **Large DB** (> 10,000 users): ~2 minutes

---

**Schema Version:** 3.0
**Last Updated:** 2025-11-30
**Compatibility:** SQLite 3.35.0+

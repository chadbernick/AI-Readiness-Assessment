-- ============================================================================
-- AI Readiness Assessment - User Management System Migration
-- Version: 3.0
-- Date: 2025-11-30
-- Description: Comprehensive user management with PE Admin, Company Admin,
--              and invitation system
-- ============================================================================

-- ============================================================================
-- SECTION 1: BACKUP EXISTING DATA (For Rollback)
-- ============================================================================

-- Create backup of users table before modification
CREATE TABLE IF NOT EXISTS users_backup_pre_migration AS
SELECT * FROM users;

-- ============================================================================
-- SECTION 2: ALTER USERS TABLE - Add New Columns
-- ============================================================================

-- Add system_role column (authorization level)
-- Separate from 'role' which represents assessment role (builder/business_user/manager)
ALTER TABLE users ADD COLUMN system_role TEXT DEFAULT 'user'
    CHECK(system_role IN ('pe_admin', 'company_admin', 'user'));

-- Add user status tracking
ALTER TABLE users ADD COLUMN status TEXT DEFAULT 'active'
    CHECK(status IN ('active', 'inactive', 'disabled'));

-- Add invitation tracking
ALTER TABLE users ADD COLUMN invited_by INTEGER REFERENCES users(id);
ALTER TABLE users ADD COLUMN invited_at TIMESTAMP;

-- Add last login tracking for security auditing
ALTER TABLE users ADD COLUMN last_login_at TIMESTAMP;

-- Add account locking for security
ALTER TABLE users ADD COLUMN locked_until TIMESTAMP;
ALTER TABLE users ADD COLUMN failed_login_attempts INTEGER DEFAULT 0;

-- ============================================================================
-- SECTION 3: CREATE INVITATIONS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS invitations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL,
    token TEXT UNIQUE NOT NULL,
    invited_by_user_id INTEGER NOT NULL,
    company_id INTEGER NOT NULL,

    -- Role assignments
    system_role TEXT NOT NULL
        CHECK(system_role IN ('pe_admin', 'company_admin', 'user')),
    assessment_role TEXT
        CHECK(assessment_role IN ('builder', 'business_user', 'manager', 'admin')),

    -- Status tracking
    status TEXT DEFAULT 'pending'
        CHECK(status IN ('pending', 'accepted', 'expired', 'revoked')),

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

-- ============================================================================
-- SECTION 4: CREATE AUDIT LOG TABLE
-- ============================================================================

-- Track all administrative actions for compliance and debugging
CREATE TABLE IF NOT EXISTS user_management_audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_user_id INTEGER,
    target_user_id INTEGER,
    action TEXT NOT NULL, -- 'create_user', 'disable_user', 'change_role', etc.
    entity_type TEXT NOT NULL, -- 'user', 'invitation', 'company'
    entity_id INTEGER,
    old_value TEXT, -- JSON snapshot of old state
    new_value TEXT, -- JSON snapshot of new state
    ip_address TEXT,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (actor_user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (target_user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================================
-- SECTION 5: CREATE COMPANIES ENHANCEMENT (Optional)
-- ============================================================================

-- Add company status tracking
ALTER TABLE companies ADD COLUMN status TEXT DEFAULT 'active'
    CHECK(status IN ('active', 'inactive', 'suspended'));

-- Add company metadata
ALTER TABLE companies ADD COLUMN max_users INTEGER DEFAULT 100;
ALTER TABLE companies ADD COLUMN subscription_tier TEXT DEFAULT 'standard'
    CHECK(subscription_tier IN ('free', 'standard', 'premium', 'enterprise'));

-- ============================================================================
-- SECTION 6: CREATE PERFORMANCE INDEXES
-- ============================================================================

-- Users table indexes
CREATE INDEX IF NOT EXISTS idx_users_system_role ON users(system_role);
CREATE INDEX IF NOT EXISTS idx_users_status ON users(status);
CREATE INDEX IF NOT EXISTS idx_users_invited_by ON users(invited_by);
CREATE INDEX IF NOT EXISTS idx_users_email_lower ON users(LOWER(email));
CREATE INDEX IF NOT EXISTS idx_users_last_login ON users(last_login_at);

-- Invitations table indexes
CREATE INDEX IF NOT EXISTS idx_invitations_email ON invitations(email);
CREATE INDEX IF NOT EXISTS idx_invitations_token ON invitations(token);
CREATE INDEX IF NOT EXISTS idx_invitations_status ON invitations(status);
CREATE INDEX IF NOT EXISTS idx_invitations_company ON invitations(company_id);
CREATE INDEX IF NOT EXISTS idx_invitations_inviter ON invitations(invited_by_user_id);
CREATE INDEX IF NOT EXISTS idx_invitations_expires ON invitations(expires_at);
CREATE INDEX IF NOT EXISTS idx_invitations_email_status ON invitations(email, status);

-- Audit log indexes
CREATE INDEX IF NOT EXISTS idx_audit_actor ON user_management_audit_log(actor_user_id);
CREATE INDEX IF NOT EXISTS idx_audit_target ON user_management_audit_log(target_user_id);
CREATE INDEX IF NOT EXISTS idx_audit_action ON user_management_audit_log(action);
CREATE INDEX IF NOT EXISTS idx_audit_created ON user_management_audit_log(created_at);
CREATE INDEX IF NOT EXISTS idx_audit_entity ON user_management_audit_log(entity_type, entity_id);

-- Companies indexes
CREATE INDEX IF NOT EXISTS idx_companies_status ON companies(status);
CREATE INDEX IF NOT EXISTS idx_companies_domain_lower ON companies(LOWER(domain));

-- ============================================================================
-- SECTION 7: CREATE VIEWS FOR COMMON QUERIES
-- ============================================================================

-- View: Active users with full details
CREATE VIEW IF NOT EXISTS v_active_users AS
SELECT
    u.id,
    u.email,
    u.first_name,
    u.last_name,
    u.role as assessment_role,
    u.system_role,
    u.status,
    u.company_id,
    c.name as company_name,
    c.domain as company_domain,
    u.invited_by,
    inviter.email as invited_by_email,
    u.invited_at,
    u.created_at,
    u.last_login_at
FROM users u
JOIN companies c ON u.company_id = c.id
LEFT JOIN users inviter ON u.invited_by = inviter.id
WHERE u.status = 'active';

-- View: Pending invitations
CREATE VIEW IF NOT EXISTS v_pending_invitations AS
SELECT
    i.id,
    i.email,
    i.token,
    i.system_role,
    i.assessment_role,
    i.company_id,
    c.name as company_name,
    i.invited_by_user_id,
    u.email as invited_by_email,
    u.first_name || ' ' || u.last_name as invited_by_name,
    i.created_at,
    i.expires_at,
    CASE
        WHEN i.expires_at < CURRENT_TIMESTAMP THEN 'expired'
        ELSE 'pending'
    END as computed_status
FROM invitations i
JOIN companies c ON i.company_id = c.id
JOIN users u ON i.invited_by_user_id = u.id
WHERE i.status = 'pending';

-- View: User hierarchy (who invited whom)
CREATE VIEW IF NOT EXISTS v_user_hierarchy AS
WITH RECURSIVE user_tree AS (
    -- Base case: PE admins (root level)
    SELECT
        id,
        email,
        system_role,
        invited_by,
        0 as depth,
        CAST(id AS TEXT) as path
    FROM users
    WHERE system_role = 'pe_admin'

    UNION ALL

    -- Recursive case: users invited by others
    SELECT
        u.id,
        u.email,
        u.system_role,
        u.invited_by,
        ut.depth + 1,
        ut.path || '->' || CAST(u.id AS TEXT)
    FROM users u
    JOIN user_tree ut ON u.invited_by = ut.id
)
SELECT * FROM user_tree;

-- ============================================================================
-- SECTION 8: CREATE TRIGGERS FOR DATA INTEGRITY
-- ============================================================================

-- Trigger: Automatically expire old invitations
CREATE TRIGGER IF NOT EXISTS trg_expire_invitations
AFTER INSERT ON invitations
BEGIN
    UPDATE invitations
    SET status = 'expired'
    WHERE status = 'pending'
    AND expires_at < CURRENT_TIMESTAMP;
END;

-- Trigger: Prevent modification of accepted invitations
CREATE TRIGGER IF NOT EXISTS trg_prevent_accepted_invitation_changes
BEFORE UPDATE ON invitations
FOR EACH ROW
WHEN OLD.status = 'accepted' AND NEW.status != 'accepted'
BEGIN
    SELECT RAISE(ABORT, 'Cannot modify an accepted invitation');
END;

-- Trigger: Log user status changes
CREATE TRIGGER IF NOT EXISTS trg_log_user_status_change
AFTER UPDATE ON users
FOR EACH ROW
WHEN OLD.status != NEW.status
BEGIN
    INSERT INTO user_management_audit_log (
        target_user_id,
        action,
        entity_type,
        entity_id,
        old_value,
        new_value
    ) VALUES (
        NEW.id,
        'status_change',
        'user',
        NEW.id,
        OLD.status,
        NEW.status
    );
END;

-- Trigger: Log system_role changes
CREATE TRIGGER IF NOT EXISTS trg_log_user_role_change
AFTER UPDATE ON users
FOR EACH ROW
WHEN OLD.system_role != NEW.system_role
BEGIN
    INSERT INTO user_management_audit_log (
        target_user_id,
        action,
        entity_type,
        entity_id,
        old_value,
        new_value
    ) VALUES (
        NEW.id,
        'system_role_change',
        'user',
        NEW.id,
        OLD.system_role,
        NEW.system_role
    );
END;

-- Trigger: Cascade disable users when company is suspended
CREATE TRIGGER IF NOT EXISTS trg_disable_users_on_company_suspend
AFTER UPDATE ON companies
FOR EACH ROW
WHEN NEW.status = 'suspended' AND OLD.status != 'suspended'
BEGIN
    UPDATE users
    SET status = 'inactive'
    WHERE company_id = NEW.id
    AND status = 'active';
END;

-- ============================================================================
-- SECTION 9: DATA VALIDATION CONSTRAINTS
-- ============================================================================

-- Ensure PE admins don't have assessment roles (they manage, not assess)
-- Note: This is enforced at application level due to SQLite limitations

-- Ensure company_admins and regular users have companies
-- Note: This is already enforced by NOT NULL constraint on company_id

-- ============================================================================
-- SECTION 10: MIGRATION METADATA
-- ============================================================================

CREATE TABLE IF NOT EXISTS schema_migrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version TEXT UNIQUE NOT NULL,
    description TEXT,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    rollback_script TEXT,
    status TEXT DEFAULT 'applied' CHECK(status IN ('applied', 'rolled_back'))
);

-- Record this migration
INSERT INTO schema_migrations (version, description, rollback_script)
VALUES (
    '3.0_user_management',
    'Add system_role, status, invitations table, and audit logging',
    'migrations/rollback_user_management.sql'
);

-- ============================================================================
-- END OF MIGRATION
-- ============================================================================

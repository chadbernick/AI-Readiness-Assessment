-- ============================================================================
-- AI Readiness Assessment - User Management Migration ROLLBACK
-- Version: 3.0
-- Date: 2025-11-30
-- Description: Rollback script to revert user management migration
-- ============================================================================

-- WARNING: This will delete all invitation data and user management audit logs
-- Ensure you have a backup before proceeding

-- ============================================================================
-- SECTION 1: VERIFY BACKUP EXISTS
-- ============================================================================

-- Manual verification required: Ensure backup file exists before running this script
-- Expected backup format: ai_readiness.db.backup_YYYYMMDD_HHMMSS

-- ============================================================================
-- SECTION 2: DROP NEW TABLES
-- ============================================================================

-- Drop audit log table
DROP TABLE IF EXISTS user_management_audit_log;

-- Drop invitations table
DROP TABLE IF EXISTS invitations;

-- Drop views
DROP VIEW IF EXISTS v_active_users;
DROP VIEW IF EXISTS v_pending_invitations;
DROP VIEW IF EXISTS v_user_hierarchy;

-- Drop schema migrations table (optional - keeps history)
-- DROP TABLE IF EXISTS schema_migrations;

-- ============================================================================
-- SECTION 3: DROP TRIGGERS
-- ============================================================================

DROP TRIGGER IF EXISTS trg_expire_invitations;
DROP TRIGGER IF EXISTS trg_prevent_accepted_invitation_changes;
DROP TRIGGER IF EXISTS trg_log_user_status_change;
DROP TRIGGER IF EXISTS trg_log_user_role_change;
DROP TRIGGER IF EXISTS trg_disable_users_on_company_suspend;

-- ============================================================================
-- SECTION 4: DROP INDEXES
-- ============================================================================

-- Users table indexes
DROP INDEX IF EXISTS idx_users_system_role;
DROP INDEX IF EXISTS idx_users_status;
DROP INDEX IF EXISTS idx_users_invited_by;
DROP INDEX IF EXISTS idx_users_email_lower;
DROP INDEX IF EXISTS idx_users_last_login;

-- Invitations table indexes (table will be dropped, but for safety)
DROP INDEX IF EXISTS idx_invitations_email;
DROP INDEX IF EXISTS idx_invitations_token;
DROP INDEX IF EXISTS idx_invitations_status;
DROP INDEX IF EXISTS idx_invitations_company;
DROP INDEX IF EXISTS idx_invitations_inviter;
DROP INDEX IF EXISTS idx_invitations_expires;
DROP INDEX IF EXISTS idx_invitations_email_status;

-- Audit log indexes
DROP INDEX IF EXISTS idx_audit_actor;
DROP INDEX IF EXISTS idx_audit_target;
DROP INDEX IF EXISTS idx_audit_action;
DROP INDEX IF EXISTS idx_audit_created;
DROP INDEX IF EXISTS idx_audit_entity;

-- Companies indexes
DROP INDEX IF EXISTS idx_companies_status;
DROP INDEX IF EXISTS idx_companies_domain_lower;

-- ============================================================================
-- SECTION 5: REMOVE COLUMNS FROM USERS TABLE
-- ============================================================================

-- SQLite doesn't support DROP COLUMN directly until version 3.35.0+
-- We need to recreate the table without the new columns

-- Step 1: Create temporary backup of users table
CREATE TABLE users_rollback_temp AS
SELECT
    id,
    email,
    password_hash,
    first_name,
    last_name,
    role,
    company_id,
    is_pe_admin,
    created_at,
    theme
FROM users;

-- Step 2: Drop the modified users table
DROP TABLE users;

-- Step 3: Recreate the original users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    first_name TEXT,
    last_name TEXT,
    role TEXT CHECK(role IN ('builder', 'business_user', 'manager', 'admin')),
    company_id INTEGER NOT NULL,
    is_pe_admin BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    theme TEXT DEFAULT 'dark' CHECK(theme IN ('light', 'dark')),
    FOREIGN KEY (company_id) REFERENCES companies(id)
);

-- Step 4: Restore original data
INSERT INTO users (
    id, email, password_hash, first_name, last_name,
    role, company_id, is_pe_admin, created_at, theme
)
SELECT
    id, email, password_hash, first_name, last_name,
    role, company_id, is_pe_admin, created_at, theme
FROM users_rollback_temp;

-- Step 5: Drop temporary table
DROP TABLE users_rollback_temp;

-- Step 6: Recreate original indexes
CREATE INDEX idx_users_company ON users(company_id);

-- ============================================================================
-- SECTION 6: REMOVE COLUMNS FROM COMPANIES TABLE
-- ============================================================================

-- Similar process for companies table

-- Step 1: Create temporary backup
CREATE TABLE companies_rollback_temp AS
SELECT
    id,
    domain,
    name,
    created_at
FROM companies;

-- Step 2: Drop the modified companies table
DROP TABLE companies;

-- Step 3: Recreate the original companies table
CREATE TABLE companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    domain TEXT UNIQUE NOT NULL,
    name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Step 4: Restore original data
INSERT INTO companies (id, domain, name, created_at)
SELECT id, domain, name, created_at
FROM companies_rollback_temp;

-- Step 5: Drop temporary table
DROP TABLE companies_rollback_temp;

-- ============================================================================
-- SECTION 7: DROP BACKUP TABLE
-- ============================================================================

DROP TABLE IF EXISTS users_backup_pre_migration;

-- ============================================================================
-- SECTION 8: UPDATE SCHEMA MIGRATIONS TABLE
-- ============================================================================

-- Mark migration as rolled back
UPDATE schema_migrations
SET status = 'rolled_back'
WHERE version = '3.0_user_management';

-- ============================================================================
-- SECTION 9: VERIFY ROLLBACK
-- ============================================================================

-- Check that users table is back to original structure
-- Expected columns: id, email, password_hash, first_name, last_name, role,
--                   company_id, is_pe_admin, created_at, theme

-- Run these queries manually to verify:
-- PRAGMA table_info(users);
-- PRAGMA table_info(companies);
-- SELECT COUNT(*) FROM users;
-- SELECT COUNT(*) FROM companies;

-- ============================================================================
-- END OF ROLLBACK
-- ============================================================================

-- MANUAL STEPS AFTER ROLLBACK:
-- 1. Verify user and company counts match pre-migration
-- 2. Test application login and basic functionality
-- 3. Consider restoring from backup file if any data issues
-- 4. Review migration_report_*.json for data that was lost

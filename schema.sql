 -- AI Readiness Assessment Database Schema

  -- Companies table (auto-created from email domains)
  CREATE TABLE IF NOT EXISTS companies (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      domain TEXT UNIQUE NOT NULL,
      name TEXT,
      status TEXT DEFAULT 'active' CHECK(status IN ('active', 'inactive', 'suspended')),
      max_users INTEGER DEFAULT 100,
      subscription_tier TEXT DEFAULT 'standard' CHECK(subscription_tier IN ('free', 'standard', 'premium', 'enterprise')),
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
  );

  -- Users table
  CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      email TEXT UNIQUE NOT NULL,
      password_hash TEXT NOT NULL,
      first_name TEXT,
      last_name TEXT,
      role TEXT CHECK(role IN ('builder', 'business_user', 'manager', 'admin')),
      company_id INTEGER NOT NULL,
      is_pe_admin BOOLEAN DEFAULT 0,

      -- User management columns
      system_role TEXT DEFAULT 'user' CHECK(system_role IN ('pe_admin', 'company_admin', 'user')),
      status TEXT DEFAULT 'active' CHECK(status IN ('active', 'inactive', 'disabled')),
      invited_by INTEGER REFERENCES users(id),
      invited_at TIMESTAMP,
      last_login_at TIMESTAMP,
      locked_until TIMESTAMP,
      failed_login_attempts INTEGER DEFAULT 0,

      -- User preferences
      theme TEXT DEFAULT 'dark' CHECK(theme IN ('light', 'dark')),

      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (company_id) REFERENCES companies(id)
  );

  -- Assessment submissions
  CREATE TABLE IF NOT EXISTS assessments (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      company_id INTEGER NOT NULL,
      role_type TEXT CHECK(role_type IN ('builder', 'business_user', 'manager')),
      assessment_month TEXT NOT NULL, -- Format: YYYY-MM
      submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (user_id) REFERENCES users(id),
      FOREIGN KEY (company_id) REFERENCES companies(id),
      UNIQUE(user_id, assessment_month, role_type)
  );

  -- Category scores for each assessment
  CREATE TABLE IF NOT EXISTS category_scores (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      assessment_id INTEGER NOT NULL,
      category_name TEXT NOT NULL,
      score INTEGER CHECK(score >= 0 AND score <= 4), -- L0 to L4
      weight REAL NOT NULL,
      evidence_text TEXT,
      evidence_links TEXT, -- JSON array of links
      FOREIGN KEY (assessment_id) REFERENCES assessments(id)
  );

  -- Computed OARS scores (cached for performance)
  CREATE TABLE IF NOT EXISTS oars_scores (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      company_id INTEGER NOT NULL,
      assessment_month TEXT NOT NULL,
      builder_avg REAL,
      business_user_avg REAL,
      manager_avg REAL,
      overall_oars REAL,
      computed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (company_id) REFERENCES companies(id),
      UNIQUE(company_id, assessment_month)
  );

  -- Teams/departments within companies (for heatmap grouping)
  CREATE TABLE IF NOT EXISTS teams (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      company_id INTEGER NOT NULL,
      team_name TEXT NOT NULL,
      FOREIGN KEY (company_id) REFERENCES companies(id),
      UNIQUE(company_id, team_name)
  );

  -- User-team associations
  CREATE TABLE IF NOT EXISTS user_teams (
      user_id INTEGER NOT NULL,
      team_id INTEGER NOT NULL,
      PRIMARY KEY (user_id, team_id),
      FOREIGN KEY (user_id) REFERENCES users(id),
      FOREIGN KEY (team_id) REFERENCES teams(id)
  );

  -- Invitations table
  CREATE TABLE IF NOT EXISTS invitations (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      email TEXT NOT NULL,
      token TEXT UNIQUE NOT NULL,
      invited_by_user_id INTEGER NOT NULL,
      company_id INTEGER NOT NULL,
      system_role TEXT NOT NULL CHECK(system_role IN ('pe_admin', 'company_admin', 'user')),
      assessment_role TEXT CHECK(assessment_role IN ('builder', 'business_user', 'manager', 'admin')),
      status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'accepted', 'expired', 'revoked')),
      expires_at TIMESTAMP NOT NULL,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      accepted_at TIMESTAMP,
      revoked_at TIMESTAMP,
      revoked_by_user_id INTEGER,
      invitation_message TEXT,
      FOREIGN KEY (invited_by_user_id) REFERENCES users(id) ON DELETE CASCADE,
      FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
      FOREIGN KEY (revoked_by_user_id) REFERENCES users(id) ON DELETE SET NULL
  );

  -- User management audit log
  CREATE TABLE IF NOT EXISTS user_management_audit_log (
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

  -- Schema migrations tracking
  CREATE TABLE IF NOT EXISTS schema_migrations (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      version TEXT UNIQUE NOT NULL,
      description TEXT,
      applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      rollback_script TEXT,
      status TEXT DEFAULT 'applied' CHECK(status IN ('applied', 'rolled_back'))
  );

  -- Indexes for performance
  CREATE INDEX IF NOT EXISTS idx_assessments_company_month ON assessments(company_id, assessment_month);
  CREATE INDEX IF NOT EXISTS idx_category_scores_assessment ON category_scores(assessment_id);
  CREATE INDEX IF NOT EXISTS idx_users_company ON users(company_id);
  CREATE INDEX IF NOT EXISTS idx_oars_company_month ON oars_scores(company_id, assessment_month);

  -- User management indexes
  CREATE INDEX IF NOT EXISTS idx_users_system_role ON users(system_role);
  CREATE INDEX IF NOT EXISTS idx_users_status ON users(status);
  CREATE INDEX IF NOT EXISTS idx_users_invited_by ON users(invited_by);
  CREATE INDEX IF NOT EXISTS idx_users_email_lower ON users(LOWER(email));
  CREATE INDEX IF NOT EXISTS idx_users_last_login ON users(last_login_at);

  -- Invitations indexes
  CREATE INDEX IF NOT EXISTS idx_invitations_email ON invitations(email);
  CREATE INDEX IF NOT EXISTS idx_invitations_token ON invitations(token);
  CREATE INDEX IF NOT EXISTS idx_invitations_status ON invitations(status);
  CREATE INDEX IF NOT EXISTS idx_invitations_company ON invitations(company_id);
  CREATE INDEX IF NOT EXISTS idx_invitations_inviter ON invitations(invited_by_user_id);
  CREATE INDEX IF NOT EXISTS idx_invitations_expires ON invitations(expires_at);

  -- Audit log indexes
  CREATE INDEX IF NOT EXISTS idx_audit_actor ON user_management_audit_log(actor_user_id);
  CREATE INDEX IF NOT EXISTS idx_audit_target ON user_management_audit_log(target_user_id);
  CREATE INDEX IF NOT EXISTS idx_audit_action ON user_management_audit_log(action);
  CREATE INDEX IF NOT EXISTS idx_audit_created ON user_management_audit_log(created_at);

  -- Companies indexes
  CREATE INDEX IF NOT EXISTS idx_companies_status ON companies(status);
  CREATE INDEX IF NOT EXISTS idx_companies_domain_lower ON companies(LOWER(domain));


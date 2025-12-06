# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Readiness Assessment Tool - A Flask-based web application for measuring organizational AI maturity across three dimensions (Builders, Business Users, Managers). Designed for private equity firms to track AI readiness across portfolio companies with multi-tenant support via email domain segregation.

## Quick Start Commands

```bash
# Setup (first time)
conda create -n ai_readiness python=3.10
conda activate ai_readiness
pip install -r requirements.txt

# Initialize database (fresh install)
python -c "from app import init_db; init_db()"

# Generate comprehensive sample data (15 companies, 106+ users, 6 months history)
# This also initializes the database automatically
python init_complete_database.py

# Run development server
python app.py
# Access at http://localhost:8080

# Production deployment
gunicorn -w 4 -b 0.0.0.0:8080 app:app

# Database inspection
sqlite3 ai_readiness.db
# Common queries:
# .schema
# SELECT * FROM companies;
# SELECT * FROM users;
# SELECT * FROM oars_scores ORDER BY assessment_month DESC;
```

## Architecture Overview

### Core Application Structure

**app.py** (Main Flask application, ~1,935 lines)
- Single-file Flask app with all routes and business logic
- Session-based authentication with domain-driven company assignment
- Key routes:
  - `/assessment/wizard/<role>` - Wizard-based guided assessment
  - `/assessment/new/<role>` - Traditional self-select assessment
  - `/admin/companies` - PE admin portfolio view with subdomain grouping
  - `/profile` - User settings including light/dark theme toggle

**rubric_config.py** (Assessment definitions, ~280 lines)
- Defines BUILDER_CATEGORIES, BUSINESS_USER_CATEGORIES, MANAGER_CATEGORIES
- Each category has: weight, levels (L0-L4 descriptions), evidence_examples
- DIMENSION_WEIGHTS: builder=45%, business_user=30%, manager=25%
- Functions: get_rubric(), calculate_weighted_average(), check_pass_criteria()

**assessment_questions.py** (Wizard questions, ~340 lines)
- Question banks for wizard-based assessments
- Each question has options with point values (0-4)
- Functions: get_questions_for_role(), calculate_category_score()
- Auto-scoring: average of question points maps to L0-L4 level

### Multi-Tenancy & Access Control

**Domain-Based Company Segregation:**
- Email domain extracted at registration: `user@acme.com` → company: `acme.com`
- Each company gets separate data views
- Special case: `cterminal.com` and `*.cterminal.com` = PE admin access

**Key Functions in app.py:**
```python
is_pe_admin_domain(domain)  # Check if domain has admin privileges
get_parent_domain(domain)   # Extract parent (sub.cterminal.com → cterminal.com)
can_view_company(user_domain, target_domain)  # Authorization check
```

**PE Admin Features:**
- Automatic admin for @cterminal.com users (see is_pe_admin_domain())
- Subdomain grouping in admin_companies view
- Portfolio-wide OARS tracking
- Access to all companies' detailed reports

### Assessment System (Dual Mode)

**Mode 1: Wizard Assessment** (Recommended)
- Template: `templates/wizard_assessment.html`
- Route: `/assessment/wizard/<role_type>`
- User answers 2-3 questions per category
- Scores auto-calculated from answer points
- Progress auto-saved to sessionStorage every 5s
- Submit → `/assessment/wizard/submit` → calls calculate_category_score()

**Mode 2: Self-Select Assessment** (Advanced)
- Template: `templates/assessment_form.html`
- Route: `/assessment/new/<role_type>`
- User directly selects L0-L4 for each category
- Can add detailed evidence and links
- Submit → `/assessment/submit`

**Both modes produce identical database structure:**
```
assessments table → category_scores table → OARS computation
```

### OARS Calculation Flow

1. User submits assessment (wizard or self-select)
2. Scores stored in `category_scores` table with weights
3. `recompute_oars(company_id, month)` function called:
   - Groups all user scores by role_type for that company/month
   - Calculates weighted average per role (using rubric weights)
   - Computes overall OARS: (builder×0.45 + business×0.30 + manager×0.25)
4. Result cached in `oars_scores` table for performance

### Database Schema

**Key tables:**
- `companies` - Auto-created from email domains
- `users` - User accounts with role (builder/business_user/manager) and system_role (pe_admin/company_admin/user)
  - `theme` column: light|dark preference
  - `status` column: active|inactive|suspended
- `assessments` - One per user/role/month
- `category_scores` - Individual L0-L4 scores with evidence
- `oars_scores` - Computed aggregate scores (cached monthly)
- `invitations` - User invitation tracking with tokens
- `user_management_audit_log` - Admin action history

**Important indexes:**
- `idx_assessments_company_month` - Fast OARS queries
- `idx_users_company` - Company data segregation
- `idx_users_email` - Login performance
- `idx_invitations_token` - Invitation lookup

### Theme System (V2 Feature)

**Default: Dark Mode**
- CSS: `static/css/modern-style.css` (1,200+ lines)
- Light mode alternative: `static/css/style.css`
- Toggle in `/profile` route
- Session stores theme preference: `session['theme']`
- Database column: `users.theme` (light|dark)

**Template logic in base.html:**
```jinja
{% if session.get('theme', 'dark') == 'dark' %}
  <link rel="stylesheet" href="modern-style.css">
{% else %}
  <link rel="stylesheet" href="style.css">
{% endif %}
```

### Visualization Stack

**Plotly for charts:**
- Heatmaps: `go.Heatmap` for category scores by team
- Trends: `go.Scatter` for time-series OARS tracking
- JSON encoding: `PlotlyJSONEncoder` for passing to templates

**Color coding:**
- L0: Red (#ef4444) - Not evident
- L1: Orange (#f59e0b) - Novice
- L2: Yellow (#eab308) - Practitioner
- L3: Cyan (#06b6d4) - Advanced
- L4: Purple (#8b5cf6) - Org standard-setter

## Important Development Patterns

### Adding New Assessment Categories

1. Edit `rubric_config.py`:
   - Add category to appropriate role's dictionary
   - Set weight (must sum to 1.0 with other categories)
   - Define L0-L4 level descriptions

2. Edit `assessment_questions.py`:
   - Add 2-3 questions for the category
   - Each option needs point value (0-4)

3. No template changes needed - renders dynamically

### Working with Sample Data

**Quick test data:** `python add_cterminal_users.py`
- Creates cterminal.com PE admins + 3 portfolio companies
- Minimal data for basic testing

**Comprehensive data:** `python init_complete_database.py`
- 15 portfolio companies with subdomains
- 106+ users across all roles (builders, business users, managers)
- 6 months of assessment history
- Automatically initializes schema and applies all updates
- Use this for realistic testing and demos

### CTerminal Domain Hierarchy

When working with PE admin features, understand the domain model:
```
cterminal.com (PE firm, gets admin rights)
  ├── acmecorp.cterminal.com (portfolio company 1)
  ├── techstartup.cterminal.com (portfolio company 2)
  └── fintech.cterminal.com (portfolio company 3)
```

All `*.cterminal.com` users can see portfolio-wide data when logged in with parent domain credentials.

### Common Modification Scenarios

**Change OARS weights:**
Edit `DIMENSION_WEIGHTS` in `rubric_config.py`

**Add new theme:**
1. Create CSS file in `static/css/`
2. Add to `users.theme` CHECK constraint
3. Update base.html template logic
4. Add option to profile.html

**Modify wizard questions:**
Edit question dictionaries in `assessment_questions.py`
- Questions render automatically in wizard
- No need to touch templates

**Change pass thresholds:**
Edit `PASS_THRESHOLDS` in `rubric_config.py`

## Testing

**Test credentials (all password: password123):**
- PE Admin: `pe.admin@cterminal.com`
- Sample users at various companies (see init_complete_database.py output for full list)
  - Builders, Business Users, and Managers across 15 portfolio companies

**Test wizard flow:**
1. Login → Dashboard
2. Click "🧙 Builder Wizard"
3. Answer questions (use arrow keys to navigate)
4. Verify auto-save (refresh page, resume)
5. Submit → check dashboard for scores

**Test PE admin view:**
1. Login as pe.admin@cterminal.com
2. Navigate to "All Companies"
3. Verify all 15 portfolio companies are visible
4. Click into company detail → check OARS trends

**Test theme toggle:**
1. Navigate to Profile
2. Select Light/Dark mode
3. Save → verify immediate change

## Key Files Reference

### Core Application
- `app.py` - All routes, business logic, OARS calculation (~1,935 lines)
- `rubric_config.py` - Assessment definitions, weights, thresholds
- `assessment_questions.py` - Wizard question banks

### Database
- `schema.sql` - Initial database schema
- `schema_update_v2.sql` - V2 theme column addition
- `migrations/schema_update_user_management.sql` - User management enhancements
- `migrations/migrate_user_management.py` - Migration script
- `migrations/validate_migration.py` - Validation script

### Data Generation Scripts
- `init_complete_database.py` - **Recommended**: One-command complete setup (15 companies, 106+ users)
- `create_15_companies.py` - Generate 15 portfolio companies with users
- `generate_mock_assessments.py` - Create historical assessment data
- `add_cterminal_users.py` - Quick minimal test data

### Templates
- `templates/base.html` - Theme-aware base template
- `templates/dashboard.html` - Main dashboard with company selector
- `templates/wizard_assessment.html` - Wizard UI with auto-save
- `templates/admin/users.html` - User management interface
- `templates/admin/companies.html` - PE admin portfolio view
- `templates/admin/company_detail.html` - Detailed company report

### Static Assets
- `static/css/modern-style.css` - Dark theme (default, ~1,200 lines)
- `static/css/style.css` - Light theme alternative

## Documentation

- `README.md` - Complete installation, deployment, and usage guide
- `UPDATES_V2.md` - V2 feature overview (wizard, PE admin, dark mode)
- `SETUP_V2_DARK_MODE.md` - Complete V2 setup guide
- `DARK_MODE_COMPLETE.md` - Dark mode implementation details
- `QUICKSTART_V2.md` - 3-minute quick start
- `V2_COMPLETE.md` - Full V2 implementation guide
- `USER_MANAGEMENT_GUIDE.md` - User management system documentation
- `migrations/README.md` - Database migration guide

## Important Routes

### Public Routes
- `/` - Landing page
- `/login` - User authentication
- `/register` - New user registration

### User Routes (Authenticated)
- `/dashboard` - Main dashboard (with optional ?company_id= for PE admin)
- `/profile` - User profile and theme settings
- `/assessment/wizard/<role_type>` - Wizard-based assessment (recommended)
- `/assessment/new/<role_type>` - Traditional self-select assessment
- `/trends` - Historical OARS trends
- `/heatmap/<role_type>` - Team performance heatmap

### Admin Routes (PE Admin or Company Admin)
- `/admin/companies` - Portfolio companies list (PE Admin only)
- `/admin/company/<id>` - Detailed company report
- `/admin/users` - User management with sorting/filtering
- `/admin/users/invite` - Invite new users
- `/admin/users/<id>/edit` - Edit user details
- `/admin/users/<id>/deactivate` - Deactivate user account

## Common Development Tasks

### Reset Database Completely
```bash
rm ai_readiness.db
python init_complete_database.py
```

### Add Custom Test User
```python
from werkzeug.security import generate_password_hash
import sqlite3

db = sqlite3.connect('ai_readiness.db')
cursor = db.cursor()

cursor.execute('''
    INSERT INTO users (email, password_hash, first_name, last_name, role, company_id, system_role, status, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
''', ('test@example.com', generate_password_hash('password123'), 'Test', 'User', 'builder', 1, 'user', 'active'))

db.commit()
db.close()
```

### Check Database Contents
```bash
# View companies
sqlite3 ai_readiness.db "SELECT id, domain, name FROM companies;"

# View users by company
sqlite3 ai_readiness.db "SELECT u.email, u.role, u.system_role, c.name FROM users u JOIN companies c ON u.company_id = c.id ORDER BY c.name, u.role;"

# View recent OARS scores
sqlite3 ai_readiness.db "SELECT c.name, o.assessment_month, o.overall_oars FROM oars_scores o JOIN companies c ON o.company_id = c.id ORDER BY o.assessment_month DESC LIMIT 20;"

# Count assessments by month
sqlite3 ai_readiness.db "SELECT assessment_month, COUNT(*) FROM assessments GROUP BY assessment_month ORDER BY assessment_month DESC;"
```

### Debugging Assessment Calculation
```python
# In Python shell or script
from app import get_db, recompute_oars

db = get_db()
company_id = 2  # RetailCo
month = '2025-11'

# This will print debug info
recompute_oars(company_id, month, db)
```

## Critical Implementation Notes

### User Roles vs System Roles
**role** (assessment type): builder | business_user | manager
- Determines which assessment rubric user takes
- Multiple users can have same role in a company
- Used for OARS dimension calculation

**system_role** (access level): pe_admin | company_admin | user
- Controls what data user can view/edit
- PE admins see all portfolio companies
- Company admins manage their company
- Regular users can only take assessments

### Domain-Based Multi-Tenancy
- Email domain = company identifier
- `user@retailco.cterminal.com` → company: `retailco.cterminal.com`
- PE admin domain: `cterminal.com` (parent of all `*.cterminal.com`)
- See `is_pe_admin_domain()` and `can_view_company()` in app.py

### OARS Calculation Caching
- OARS computed per company per month
- Cached in `oars_scores` table
- Recomputed when new assessment submitted for that company/month
- Function: `recompute_oars(company_id, assessment_month)`

### Wizard Assessment Auto-Save
- Progress saved to browser sessionStorage every 5 seconds
- Resume functionality on page refresh
- Stored as JSON with category answers
- Cleared on successful submission

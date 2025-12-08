# AI Readiness Assessment Tool
<img width="1265" height="865" alt="Screenshot 2025-12-08 at 12 03 15 PM" src="https://github.com/user-attachments/assets/046082d3-4d29-4e2c-8174-199081f48c34" />

A comprehensive self-assessment platform for measuring organizational AI readiness across three key dimensions: Builders, Business Users, and Managers. Designed for private equity firms to track AI maturity across portfolio companies.

<img width="1243" height="977" alt="Screenshot 2025-12-08 at 12 03 34 PM" src="https://github.com/user-attachments/assets/ffbb69c6-1df1-449c-a8ef-56b61ceea0ee" />

<img width="2" height="1" alt="Screenshot 2025-12-08 at 12 03 57 PM" src="https://github.com/user-attachments/assets/3ccd33b4-3c6b-45de-93ce-e1157676757c" />

<img width="1241" height="1163" alt="Screenshot 2025-12-08 at 12 04 03 PM" src="https://github.com/user-attachments/assets/10948e31-8796-49e5-8fa5-2112a6338392" />

## Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Detailed Installation](#detailed-installation)
- [Sample Data Generation](#sample-data-generation)
- [User Types & Access](#user-types--access)
- [OARS Calculation](#oars-calculation)
- [Architecture](#architecture)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

---

## Features

### Assessment Dimensions

- **Builders** (45% weight): Engineers, data scientists, ML/MLOps specialists
  - 10 categories including AI Fundamentals, RAG Systems, MLOps, Security, Cost Engineering
  - Focus on technical implementation and operational excellence

- **Business Users** (30% weight): Analysts, sales, operations, marketing
  - 6 categories including AI Literacy, Workflow Integration, Prompting, Impact Measurement
  - Focus on practical AI adoption and productivity gains

- **Managers** (25% weight): Leaders, enablement teams, shared services
  - 8 categories including Portfolio Prioritization, Talent Strategy, Governance, Budget Management
  - Focus on strategic oversight and organizational enablement

### Scoring Scale (L0-L4)

- **L0**: Not evident - No observable progress
- **L1**: Novice - Beginning stages, ad-hoc efforts
- **L2**: Practitioner - Systematic approach, some documentation
- **L3**: Advanced - Established processes, measurable outcomes
- **L4**: Organization standard-setter - Industry-leading, shared best practices

### Key Capabilities

✅ **Multi-Company Support**: Segregated dashboards for portfolio companies
✅ **Role-Based Access**: PE Admin, Company Admin, and User roles
✅ **Historical Tracking**: Monthly assessments with 6-month trend analysis
✅ **Evidence-Linked Scoring**: Artifact tracking and proof of progress
✅ **Interactive Visualizations**: Heatmaps, trend charts, progress circles
✅ **Portfolio Analytics**: Aggregate metrics across all companies (PE Admin)
✅ **Company Selector**: Drill down into individual company performance
✅ **Automated OARS Calculation**: Weighted scoring with pass/fail thresholds

---

## Quick Start

### Prerequisites

- **Anaconda** or **Miniconda** installed ([Download](https://www.anaconda.com/download))
- **Python 3.10** or higher
- **Git** (optional, for cloning)
- **macOS, Linux, or Windows** with terminal access

### 5-Minute Setup

```bash
# 1. Navigate to the project directory
cd /path/to/AI_readiness

# 2. Create and activate conda environment
conda create -n ai_readiness python=3.10 -y
conda activate ai_readiness

# 3. Install dependencies
pip install -r requirements.txt

# 4. Initialize database and generate sample data
python init_complete_database.py

# 5. Run the application
python app.py
```

**Access the application:** http://localhost:8080

**Default credentials:**
- PE Admin: `pe.admin@cterminal.com` / `password123`
- Sample users: See [Sample Data](#sample-data-generation) section

---

## Detailed Installation

### Step 1: Environment Setup

#### Create Anaconda Environment

```bash
# Create a new conda environment with Python 3.10
conda create -n ai_readiness python=3.10 -y

# Activate the environment
conda activate ai_readiness

# Verify Python version
python --version  # Should show Python 3.10.x
```

#### Install Required Packages

```bash
# Install all dependencies from requirements.txt
pip install -r requirements.txt

# Verify installation
pip list | grep -E "Flask|plotly|Werkzeug"
```

**Expected output:**
```
Flask                  3.0.0
plotly                 5.18.0
Werkzeug               3.0.1
```

### Step 2: Database Initialization

The application uses **SQLite** for data storage. Initialize the database schema:

#### Option A: Initialize Empty Database

```bash
# Create database schema only (no sample data)
python -c "from app import init_db; init_db()"
```

This creates an empty `ai_readiness.db` file with all required tables.

#### Option B: Initialize with Comprehensive Sample Data (Recommended)

```bash
# Create database schema + 15 companies + 106 users + 6 months of assessments
python init_complete_database.py
```

**What this creates:**
- ✅ Complete database schema
- ✅ 15 portfolio companies across 9 industries
- ✅ 106 sample users with realistic names
- ✅ 630 assessments spanning 6 months
- ✅ 90 OARS score entries
- ✅ PE Admin account: `pe.admin@cterminal.com`

### Step 3: Verify Database Creation

```bash
# Check that database file exists
ls -lh ai_readiness.db

# Expected output: ai_readiness.db file (several MB)

# Inspect database contents
sqlite3 ai_readiness.db "SELECT COUNT(*) FROM companies;"
# Expected: 15

sqlite3 ai_readiness.db "SELECT COUNT(*) FROM users;"
# Expected: 106+

sqlite3 ai_readiness.db "SELECT COUNT(*) FROM assessments;"
# Expected: 630+
```

---

## Sample Data Generation

### Using the Initialization Script

The `init_complete_database.py` script generates a complete demo environment:

```bash
python init_complete_database.py
```

**Output:**
```
======================================================================
INITIALIZING COMPLETE AI READINESS DATABASE
======================================================================

[1/5] Dropping existing database...
[2/5] Initializing schema...
[3/5] Creating PE admin user...
[4/5] Generating 15 companies with users and assessments...
[5/5] Complete!

Summary:
  Companies: 15
  Total Users: 106
  Assessments: 630
  OARS Scores: 90
  Date Range: 2025-06 to 2025-11

Access at: http://localhost:8080
PE Admin: pe.admin@cterminal.com / password123
```

### Sample Companies Created

| Company | Industry | Size | Users | Maturity |
|---------|----------|------|-------|----------|
| RetailCo Inc | Retail | Medium | 7 | Medium |
| HealthTech Solutions | Healthcare | Large | 8 | High |
| AutoParts Manufacturing | Manufacturing | Medium | 7 | Low |
| CloudOps Technologies | Technology | Large | 8 | High |
| PharmaCo Research | Healthcare | Medium | 7 | Medium |
| SteelWorks Industries | Manufacturing | Large | 8 | Low |
| InvestBank Capital | Finance | Medium | 7 | Medium |
| FastShip Logistics | Logistics | Medium | 7 | Medium |
| EnergyPlus Corp | Energy | Large | 8 | Low |
| MediaHub Productions | Media | Small | 5 | Medium |
| ConsultPro Services | Professional Services | Medium | 7 | High |
| InnovateSoft Inc | Technology | Medium | 7 | High |
| FashionTrends Retail | Retail | Small | 5 | Medium |
| DataSphere Analytics | Technology | Medium | 7 | High |
| Cterminal (PE Firm) | Private Equity | - | 1 | - |

### Manual Data Generation (Alternative)

If you prefer step-by-step control:

```bash
# 1. Initialize empty database
python -c "from app import init_db; init_db()"

# 2. Create PE admin user
python create_pe_admin.py

# 3. Generate companies and users
python create_15_companies.py

# This runs automatically during create_15_companies.py:
# python generate_mock_assessments.py
```

---

## User Types & Access

### PE Admin

**Credentials:** `pe.admin@cterminal.com` / `password123`

**Capabilities:**
- View ALL 15 portfolio companies on `/admin/companies`
- See portfolio-wide aggregate metrics on `/dashboard`
- Drill down into individual companies via company selector
- Access detailed company reports at `/admin/company/<id>`
- Manage users across all companies at `/admin/users`
- View portfolio trends at `/trends`

**Special Features:**
- Dashboard shows "Portfolio Overview" by default
- Dropdown selector to switch between companies
- Aggregate OARS across all portfolio companies
- Compare company performance

### Company Admin

**Create via CLI:**
```bash
sqlite3 ai_readiness.db "UPDATE users SET system_role = 'company_admin' WHERE email = 'user@company.com';"
```

**Capabilities:**
- View only their company's data
- Manage users within their company
- Access company dashboards and reports
- Cannot see other portfolio companies

### Regular User

**Sample users** (all with password `password123`):
- Builders: Engineers and data scientists at each company
- Business Users: Analysts and operations staff
- Managers: Team leads and directors

**Capabilities:**
- Take monthly assessments for their role
- View personal assessment history
- See company OARS scores
- Access company dashboards
- Cannot manage users or access other companies

### Creating Additional Users

#### Via Web Interface

1. Navigate to http://localhost:8080/register
2. Fill in registration form
3. Use email domain matching existing company (e.g., `@retailco.cterminal.com`)
4. User automatically assigned to matching company

#### Via Script

```bash
# Create a custom user
sqlite3 ai_readiness.db << EOF
INSERT INTO users (email, password_hash, first_name, last_name, role, company_id, system_role, status, created_at)
VALUES (
  'jane.doe@retailco.cterminal.com',
  'pbkdf2:sha256:600000$...',  -- Use generate_password_hash('password')
  'Jane',
  'Doe',
  'builder',
  2,  -- RetailCo company_id
  'user',
  'active',
  CURRENT_TIMESTAMP
);
EOF
```

---

## Running the Application

### Development Mode

```bash
# Activate conda environment
conda activate ai_readiness

# Run Flask development server
python app.py
```

**Output:**
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:8080
 * Running on http://192.168.68.62:8080
```

**Access points:**
- Local: http://localhost:8080
- Network: http://192.168.68.62:8080 (from other devices on same network)

### Production Mode

Use a production WSGI server like **Gunicorn**:

```bash
# Install Gunicorn
pip install gunicorn

# Run with 4 worker processes
gunicorn -w 4 -b 0.0.0.0:8080 app:app

# With logging
gunicorn -w 4 -b 0.0.0.0:8080 app:app --access-logfile access.log --error-logfile error.log
```

### Background Process

```bash
# Run in background with nohup
nohup python app.py > app.log 2>&1 &

# Check if running
ps aux | grep "python app.py"

# View logs
tail -f app.log

# Stop the process
pkill -f "python app.py"
```

---

## OARS Calculation

### Organization AI Readiness Score (OARS)

OARS is a weighted composite score calculated monthly based on user assessments.

### Dimension Weights

```
OARS = (Builder_Avg × 0.45) + (Business_User_Avg × 0.30) + (Manager_Avg × 0.25)
```

- **Builders**: 45% - Technical implementation foundation
- **Business Users**: 30% - Adoption and productivity impact
- **Managers**: 25% - Strategic oversight and enablement

### Category Weights (Builders Example)

Within each dimension, categories have different weights:

```python
BUILDER_CATEGORIES = {
    'AI Fundamentals & Evals': 15%,
    'RAG System Design': 12%,
    'Modeling & Tuning': 10%,
    'Data Engineering & Quality': 12%,
    'MLOps / LLMOps': 12%,
    'Security, Privacy, Safety': 10%,
    'App Integration & UX': 10%,
    'Cost/Latency Engineering': 10%,
    'Product Thinking & ROI': 10%,
    'Documentation & Reuse': 9%
}
```

### Pass Thresholds

**Builders** (must meet ALL criteria):
- Average score ≥ 2.8
- Security/Privacy ≥ 2.0
- MLOps ≥ 2.0
- Data Quality ≥ 2.0

**Business Users**:
- Average score ≥ 2.6
- AI Literacy & Safe Use ≥ 2.0

**Managers**:
- Average score ≥ 2.8
- Governance & Risk ≥ 3.0

### Calculation Flow

1. **Individual Assessment**: User completes assessment for their role
2. **Category Scoring**: Each category scored L0-L4 with evidence
3. **Weighted Average**: Category scores × weights = Role dimension score
4. **Aggregation**: Multiple users' scores averaged per role
5. **OARS Calculation**: Weighted sum of three dimensions
6. **Storage**: Cached in `oars_scores` table for historical tracking

---

## Architecture

### Technology Stack

- **Backend**: Flask 3.0 (Python web framework)
- **Database**: SQLite (embedded, no separate server needed)
- **Frontend**: Jinja2 templates with modern CSS
- **Visualizations**: Plotly.js for interactive charts
- **Security**: Werkzeug password hashing, Flask sessions

### Database Schema

**Core Tables:**
- `companies` - Portfolio companies
- `users` - User accounts with role-based access
- `assessments` - Monthly assessment submissions
- `category_scores` - Individual category scores with evidence
- `oars_scores` - Cached OARS calculations by company/month
- `invitations` - User invitation system
- `user_management_audit_log` - Admin action tracking

**Relationships:**
```
companies (1) ←→ (N) users
users (1) ←→ (N) assessments
assessments (1) ←→ (N) category_scores
companies (1) ←→ (N) oars_scores
```

### File Structure

```
AI_readiness/
├── app.py                           # Main Flask application (1700+ lines)
├── rubric_config.py                  # Assessment rubrics and weights
├── assessment_questions.py           # Question library by category
├── schema.sql                        # Database schema definition
├── requirements.txt                  # Python dependencies
├── init_complete_database.py         # One-command setup script
├── create_pe_admin.py                # PE admin user creation
├── create_15_companies.py            # Company and user generation
├── generate_mock_assessments.py      # Historical assessment data
├── test_pe_admin_fixes.py            # Integration tests
├── ai_readiness.db                   # SQLite database (created on init)
├── templates/                        # HTML templates
│   ├── base.html                     # Base layout with navigation
│   ├── index.html                    # Landing page
│   ├── login.html                    # Login form
│   ├── register.html                 # User registration
│   ├── dashboard.html                # Main dashboard with company selector
│   ├── trends.html                   # Trend visualization
│   ├── heatmap.html                  # Team performance heatmap
│   ├── profile.html                  # User profile management
│   ├── assessment_wizard.html        # Multi-step assessment form
│   ├── admin/
│   │   ├── users.html                # User management (sortable)
│   │   ├── companies.html            # Company listing
│   │   ├── company_detail.html       # Detailed company report
│   │   └── invite_user.html          # User invitation form
│   └── admin_companies.html          # Legacy admin view
└── static/
    └── css/
        └── modern-style.css          # Premium dark/light theme CSS
```

### Key Routes

| Route | Access | Description |
|-------|--------|-------------|
| `/` | Public | Landing page |
| `/login` | Public | User authentication |
| `/register` | Public | New user registration |
| `/dashboard` | Authenticated | Role-specific dashboard |
| `/dashboard?company_id=X` | PE Admin | Company-specific view |
| `/trends` | Authenticated | Historical trend analysis |
| `/heatmap/<role>` | Authenticated | Team performance heatmap |
| `/assessment/wizard/<role>` | Authenticated | Multi-step assessment form |
| `/admin/companies` | PE Admin | Portfolio company listing |
| `/admin/company/<id>` | PE Admin | Detailed company report |
| `/admin/users` | PE Admin | User management interface |
| `/admin/users/invite` | PE Admin | Send user invitation |

---

## Deployment

### Environment Configuration

#### Development

```bash
# .env (create this file)
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=dev-secret-key-change-in-production
DATABASE_PATH=ai_readiness.db
PORT=8080
```

Load environment variables:
```bash
export $(cat .env | xargs)
python app.py
```

#### Production

**1. Generate Secure Secret Key**

```bash
python -c "import secrets; print(secrets.token_hex(32))"
# Output: 8f3c2a1b... (use this as SECRET_KEY)
```

**2. Set Environment Variables**

```bash
export FLASK_ENV=production
export SECRET_KEY="8f3c2a1b..."  # Use generated key
export DATABASE_PATH="/var/www/ai_readiness/ai_readiness.db"
```

**3. Run with Gunicorn**

```bash
gunicorn -w 4 \
  -b 0.0.0.0:8080 \
  --access-logfile /var/log/ai_readiness/access.log \
  --error-logfile /var/log/ai_readiness/error.log \
  --log-level info \
  app:app
```

### Systemd Service (Linux)

Create `/etc/systemd/system/ai-readiness.service`:

```ini
[Unit]
Description=AI Readiness Assessment Platform
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/var/www/ai_readiness
Environment="PATH=/opt/anaconda/envs/ai_readiness/bin"
Environment="SECRET_KEY=your-secret-key-here"
Environment="FLASK_ENV=production"
ExecStart=/opt/anaconda/envs/ai_readiness/bin/gunicorn -w 4 -b 127.0.0.1:8080 app:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable and start:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable ai-readiness
sudo systemctl start ai-readiness
sudo systemctl status ai-readiness
```

### Nginx Reverse Proxy

Create `/etc/nginx/sites-available/ai-readiness`:

```nginx
server {
    listen 80;
    server_name ai-readiness.yourcompany.com;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /var/www/ai_readiness/static;
        expires 30d;
    }
}
```

**Enable site:**
```bash
sudo ln -s /etc/nginx/sites-available/ai-readiness /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Database Backup

```bash
# Create backup
sqlite3 ai_readiness.db ".backup backup_$(date +%Y%m%d_%H%M%S).db"

# Automated daily backups (crontab)
0 2 * * * cd /var/www/ai_readiness && sqlite3 ai_readiness.db ".backup backups/backup_\$(date +\%Y\%m\%d).db"

# Keep last 30 days
find /var/www/ai_readiness/backups -name "backup_*.db" -mtime +30 -delete
```

---

## Troubleshooting

### Common Issues

#### Database Locked Error

**Symptom:** `sqlite3.OperationalError: database is locked`

**Solutions:**
```bash
# 1. Check for multiple app instances
ps aux | grep "python app.py"
# Kill duplicate processes: kill <PID>

# 2. Check file permissions
ls -l ai_readiness.db
chmod 644 ai_readiness.db

# 3. Enable WAL mode for better concurrency
sqlite3 ai_readiness.db "PRAGMA journal_mode=WAL;"
```

#### Port Already in Use

**Symptom:** `OSError: [Errno 48] Address already in use`

**Solutions:**
```bash
# Find process using port 8080
lsof -i :8080

# Kill the process
kill -9 <PID>

# Or change port in app.py
# app.run(host='0.0.0.0', port=8081, debug=True)
```

#### Import Errors

**Symptom:** `ModuleNotFoundError: No module named 'flask'`

**Solutions:**
```bash
# Verify conda environment is activated
conda info --envs
# Should show * next to ai_readiness

# Activate if needed
conda activate ai_readiness

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

#### Template Not Found

**Symptom:** `jinja2.exceptions.TemplateNotFound: dashboard.html`

**Solutions:**
```bash
# Verify templates directory exists
ls -la templates/

# Check current working directory
pwd
# Should be in AI_readiness/ directory

# Run from correct directory
cd /path/to/AI_readiness
python app.py
```

#### PE Admin Can't See All Companies

**Symptom:** PE admin only sees 1 company

**Solutions:**
```bash
# Verify system_role is set correctly
sqlite3 ai_readiness.db "SELECT id, email, system_role FROM users WHERE email LIKE '%pe.admin%';"

# Expected output: system_role should be 'pe_admin'

# If not, fix it:
sqlite3 ai_readiness.db "UPDATE users SET system_role = 'pe_admin' WHERE email = 'pe.admin@cterminal.com';"

# Restart application
```

#### Trends Page Shows Error

**Symptom:** `TypeError: unsupported operand type(s) for /: 'NoneType' and 'float'`

**Solutions:**
- This was fixed in the latest version
- Ensure you're running the updated code
- Clear browser cache (Cmd+Shift+R or Ctrl+F5)
- Check that sample data was generated properly

### Logs and Debugging

```bash
# Enable Flask debug mode (development only)
export FLASK_DEBUG=1
python app.py

# Check database contents
sqlite3 ai_readiness.db << EOF
.headers on
.mode column
SELECT * FROM companies LIMIT 5;
SELECT email, system_role, status FROM users LIMIT 10;
EOF

# View recent assessments
sqlite3 ai_readiness.db "SELECT assessment_month, COUNT(*) FROM assessments GROUP BY assessment_month ORDER BY assessment_month DESC LIMIT 6;"

# Check OARS scores
sqlite3 ai_readiness.db "SELECT c.name, o.assessment_month, o.overall_oars FROM oars_scores o JOIN companies c ON o.company_id = c.id ORDER BY o.assessment_month DESC LIMIT 10;"
```

### Performance Optimization

```bash
# Vacuum database to reclaim space and optimize
sqlite3 ai_readiness.db "VACUUM;"

# Analyze query performance
sqlite3 ai_readiness.db "EXPLAIN QUERY PLAN SELECT * FROM oars_scores WHERE company_id = 1;"

# Add indexes for better performance
sqlite3 ai_readiness.db "CREATE INDEX IF NOT EXISTS idx_assessments_company_month ON assessments(company_id, assessment_month);"
```

---

## Security Considerations

### Production Checklist

- [ ] Change `SECRET_KEY` to a cryptographically secure random value
- [ ] Use HTTPS (set up SSL certificate with Let's Encrypt)
- [ ] Enable firewall and restrict port access
- [ ] Implement rate limiting (use Flask-Limiter)
- [ ] Regular database backups (automated with cron)
- [ ] Update dependencies regularly (`pip list --outdated`)
- [ ] Review user permissions periodically
- [ ] Enable audit logging for admin actions
- [ ] Use strong password policy
- [ ] Implement session timeout
- [ ] Add CSRF protection (Flask-WTF)
- [ ] Sanitize user inputs (prevent XSS)
- [ ] Restrict file upload types and sizes
- [ ] Monitor application logs for suspicious activity

### Password Requirements

Current implementation accepts any password. For production, enforce:
- Minimum 12 characters
- Mix of uppercase, lowercase, numbers, symbols
- No common passwords
- Password expiration (90 days)

### Data Privacy

- PII is stored in the database (names, emails)
- Assessment evidence may contain sensitive information
- Implement data retention policies
- Provide user data export/deletion capabilities (GDPR compliance)
- Encrypt database at rest for sensitive environments

---

## Support

### Getting Help

1. Check this README for common issues
2. Review application logs: `tail -f app.log`
3. Inspect database: `sqlite3 ai_readiness.db`
4. Check Flask documentation: https://flask.palletsprojects.com/
5. Verify sample data: `python test_pe_admin_fixes.py`

### Reporting Issues

When reporting issues, include:
- Python version: `python --version`
- Flask version: `pip show Flask`
- Operating system
- Full error traceback
- Steps to reproduce
- Sample data used

### Feature Requests

Contact your system administrator or development team with:
- Clear description of desired feature
- Use case and business justification
- Expected behavior
- Priority level

---

## License

**Proprietary Software**

Copyright © 2025. All rights reserved.

This software is licensed exclusively for use by authorized private equity firms and their portfolio companies. Unauthorized copying, modification, distribution, or use is strictly prohibited.

For licensing inquiries, contact your account manager.

---

## Version History

- **v3.0** (2025-11-30)
  - Added PE admin portfolio-wide views
  - Implemented company selector on dashboard
  - Fixed None value handling in trends
  - Added comprehensive sample data generation
  - Created initialization scripts
  - Updated README with complete deployment guide

- **v2.0** (2025-11)
  - Added user management system
  - Implemented role-based access control
  - Created admin interface
  - Added invitation system

- **v1.0** (2025-10)
  - Initial release
  - Core assessment functionality
  - OARS calculation engine
  - Basic dashboard and reporting

---

**Built with ❤️ for AI-forward organizations**

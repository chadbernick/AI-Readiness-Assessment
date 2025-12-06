# AI Readiness Assessment Tool - Project Summary

## Overview

A comprehensive web-based assessment platform for measuring organizational AI maturity across three critical dimensions, designed specifically for private equity firms to track and benchmark AI readiness across portfolio companies.

## Key Features Implemented

### 1. Multi-Dimensional Assessment Framework
- **Builders** (45% weight): 10 categories covering AI fundamentals, RAG, modeling, data quality, MLOps, security, UX, cost optimization, product thinking, and documentation
- **Business Users** (30% weight): 6 categories covering AI literacy, workflow integration, prompting, productivity impact, data hygiene, and template sharing
- **Managers** (25% weight): 8 categories covering portfolio prioritization, talent strategy, governance, operating rhythm, vendor strategy, enablement, budgeting, and outcome ownership

### 2. Behavior-Based L0-L4 Scoring
- **L0**: Not evident
- **L1**: Novice - Basic awareness
- **L2**: Practitioner - Consistent application
- **L3**: Advanced - Systematic optimization
- **L4**: Organization standard-setter

### 3. User Management
- Email-based registration with automatic company assignment via domain
- Role-based access (Builder, Business User, Manager, PE Admin)
- Secure password hashing
- Session management

### 4. Assessment Capabilities
- Dynamic forms generated from rubric configuration
- Evidence tracking with text descriptions and artifact links
- Monthly submission tracking
- Historical data retention
- Weighted scoring calculations

### 5. Analytics & Visualization
- **Organization AI Readiness Score (OARS)**: Weighted composite score
- **Heatmaps**: Interactive category performance by team member (Plotly)
- **Trend Charts**: Time-series visualization of OARS and dimension scores
- **Company Dashboards**: Individual company performance tracking
- **PE Admin Portal**: Portfolio-wide oversight and comparison

### 6. Data Architecture
- **SQLite database** with normalized schema
- Company-segregated data via email domains
- Historical assessment tracking by month
- Category-level score storage with evidence
- Computed OARS caching for performance
- Support for team/department grouping

## Technical Stack

### Backend
- **Framework**: Flask 3.0
- **Database**: SQLite 3
- **Authentication**: Werkzeug security (password hashing, sessions)
- **Data Processing**: Python 3.10+

### Frontend
- **UI Framework**: Bootstrap 5.1.3
- **Visualization**: Plotly 5.18
- **Template Engine**: Jinja2 (Flask)
- **JavaScript**: Vanilla JS (no build tools needed)

### Deployment
- **Environment**: Anaconda/Miniconda
- **Server**: Flask dev server (proof of concept) or Gunicorn (production)
- **Portability**: Self-contained, file-based database
- **Platform**: Cross-platform (macOS, Linux, Windows)

## Project Structure

```
ai_readiness/
├── app.py                      # Main Flask application (360 lines)
├── rubric_config.py           # Assessment rubrics and scoring logic (280 lines)
├── schema.sql                 # Database schema
├── requirements.txt           # Python dependencies
├── setup.sh                   # Automated setup script
├── create_sample_data.py     # Sample data generator for testing
├── README.md                  # Complete documentation
├── QUICKSTART.md             # 5-minute setup guide
├── PROJECT_SUMMARY.md        # This file
├── .gitignore                # Git exclusions
├── templates/                # HTML templates (11 files)
│   ├── base.html             # Base template with navigation
│   ├── index.html            # Landing page
│   ├── register.html         # User registration
│   ├── login.html            # User login
│   ├── dashboard.html        # Main dashboard
│   ├── assessment_form.html  # Dynamic assessment form
│   ├── heatmap.html          # Category heatmap visualization
│   ├── trends.html           # Time-series trends
│   ├── admin_companies.html  # PE admin company list
│   └── admin_company_detail.html  # Company detail view
└── static/
    └── css/
        └── style.css          # Custom styling

```

## Database Schema

**Tables:**
1. `companies` - Company/organization records (auto-created from email domains)
2. `users` - User accounts with role assignments
3. `assessments` - Assessment submissions (monthly tracking)
4. `category_scores` - Individual category scores with evidence
5. `oars_scores` - Computed organizational scores (cached)
6. `teams` - Department/team groupings (optional)
7. `user_teams` - User-team associations

**Key Relationships:**
- Users belong to companies (via email domain)
- Assessments link users, companies, and time periods
- Category scores link to assessments with weights and evidence
- OARS scores aggregate assessment data by company/month

## Scoring Algorithm

1. **Category Scores**: L0-L4 (0-4) for each rubric category
2. **Dimension Average**: Weighted average of category scores
3. **OARS Calculation**:
   ```
   OARS = (Builders × 0.45) + (Business Users × 0.30) + (Managers × 0.25)
   ```
4. **Pass Thresholds**: Role-specific minimums for critical categories

## Pass Criteria

**Builders:**
- Overall average ≥ 2.8
- Security/Privacy ≥ 2.0
- MLOps ≥ 2.0
- Data Quality ≥ 2.0

**Business Users:**
- Overall average ≥ 2.6
- AI Literacy & Safe Use ≥ 2.0

**Managers:**
- Overall average ≥ 2.8
- Governance & Risk ≥ 3.0

## Use Cases

### For Portfolio Companies
1. Self-assess AI capabilities monthly
2. Track improvement over time
3. Identify capability gaps
4. Link evidence to demonstrate progress
5. Benchmark against thresholds

### For Private Equity Firms
1. Compare AI maturity across portfolio companies
2. Identify investment opportunities in AI enablement
3. Track ROI on AI initiatives
4. Support due diligence for new acquisitions
5. Create board-ready reports

## Deployment Options

### 1. Local Development/Testing
```bash
./setup.sh
python app.py
```
Access at: http://localhost:5000

### 2. Self-Hosted Server
```bash
# With Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 3. SSH/Remote Server
```bash
scp -r . user@server:/path/
ssh user@server
cd /path/to/ai_readiness
conda activate ai_readiness
python app.py
```

### 4. Production Considerations
- Use reverse proxy (nginx/Apache) for HTTPS
- Set secure SECRET_KEY environment variable
- Implement rate limiting
- Regular database backups
- Consider upgrading to PostgreSQL for scale

## Customization Points

### Easy Customizations
1. **Rubrics**: Edit `rubric_config.py`
   - Add/remove categories
   - Adjust weights
   - Modify level descriptions
   - Change pass thresholds

2. **OARS Weights**: Modify `DIMENSION_WEIGHTS` in `rubric_config.py`

3. **Branding**: Update templates and `static/css/style.css`

4. **Email Domains**: Automatic, no configuration needed

### Advanced Customizations
1. **Authentication**: Add SSO/OAuth (modify `app.py`)
2. **Database**: Migrate to PostgreSQL (update schema and connection)
3. **Reports**: Add PDF export functionality
4. **API**: Add REST endpoints for integrations
5. **Notifications**: Email reminders for monthly assessments

## Security Features

- Password hashing with Werkzeug
- SQL injection protection (parameterized queries)
- Session management with secure cookies
- XSS protection via Jinja2 auto-escaping
- CSRF considerations (can add Flask-WTF)
- Company data segregation by domain

## Performance Characteristics

- **Database**: SQLite supports 100s of users easily
- **Caching**: OARS scores cached in database
- **Scalability**: For 1000+ users, migrate to PostgreSQL
- **Response Time**: Sub-second for typical operations
- **Concurrent Users**: Flask dev server ~10, Gunicorn ~100+

## Testing

**Sample Data Generator:**
```bash
python create_sample_data.py
```

Creates:
- 3 sample companies
- 6 sample users (2 per company)
- 1 PE admin user
- 6 months of assessment history
- Realistic score progression

**Test Credentials:**
- `john.builder@acme.com` / `password123`
- `admin@pe-firm.com` / `password123` (PE Admin)

## Future Enhancement Opportunities

1. **Comparative Analytics**: Cross-company benchmarking
2. **Export/Import**: Excel/CSV data exchange
3. **Notifications**: Email reminders for monthly assessments
4. **Peer Reviews**: 360-degree feedback capability
5. **Action Plans**: Gap remediation tracking
6. **Mobile App**: Native iOS/Android apps
7. **API**: REST API for integrations
8. **Reports**: Automated PDF report generation
9. **Machine Learning**: Predictive analytics on trends
10. **Gamification**: Badges/achievements for progress

## Files Summary

| File | Lines | Purpose |
|------|-------|---------|
| app.py | 360 | Main Flask application |
| rubric_config.py | 280 | Rubric definitions and scoring |
| schema.sql | 90 | Database schema |
| create_sample_data.py | 180 | Test data generator |
| templates/*.html | ~800 | UI templates |
| README.md | 250 | Complete documentation |
| QUICKSTART.md | 100 | Quick start guide |

**Total Project Size**: ~2,000 lines of code + documentation

## Success Metrics

The tool enables organizations to:
1. ✅ Quantify AI readiness with standardized metrics
2. ✅ Track improvement month-over-month
3. ✅ Identify specific capability gaps
4. ✅ Compare across teams and companies
5. ✅ Link evidence to demonstrate progress
6. ✅ Generate executive-ready visualizations
7. ✅ Support data-driven AI investment decisions

## Maintenance

**Minimal ongoing maintenance required:**
- Backup database regularly (simple file copy)
- Update dependencies occasionally (`pip install -U -r requirements.txt`)
- Review and update rubrics annually
- Monitor disk space (SQLite file grows slowly)

## License & Usage

Proprietary tool for authorized private equity firms and portfolio companies. Customize and deploy as needed for your organization.

---

**Created**: November 2025
**Version**: 1.0
**Status**: Production-ready proof of concept

# System Architecture

## Application Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER ACCESS                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  [Browser] ──> http://localhost:5000                            │
│                                                                  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FLASK APPLICATION                           │
│                         (app.py)                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Routes:                                                         │
│  • /                    - Landing page                          │
│  • /register            - User registration                     │
│  • /login               - Authentication                        │
│  • /dashboard           - Main dashboard                        │
│  • /assessment/new      - Assessment form                       │
│  • /assessment/submit   - Submit scores                         │
│  • /heatmap            - Category heatmap                       │
│  • /trends             - Trend visualization                    │
│  • /admin/companies    - PE admin portfolio view               │
│                                                                  │
└────────────┬───────────────────────────┬────────────────────────┘
             │                           │
             │                           │
             ▼                           ▼
┌────────────────────────┐   ┌──────────────────────────┐
│   RUBRIC ENGINE        │   │    TEMPLATE ENGINE       │
│  (rubric_config.py)    │   │      (Jinja2)           │
├────────────────────────┤   ├──────────────────────────┤
│                        │   │                          │
│ • Get rubric by role   │   │ • Render HTML            │
│ • Calculate weighted   │   │ • Dynamic forms          │
│   averages             │   │ • Inject data            │
│ • Check pass criteria  │   │ • Format output          │
│ • Compute OARS         │   │                          │
│                        │   │ Templates:               │
└────────────┬───────────┘   │ • base.html              │
             │               │ • dashboard.html         │
             │               │ • assessment_form.html   │
             │               │ • heatmap.html          │
             │               │ • trends.html           │
             │               │ • admin_*.html          │
             │               │                          │
             │               └──────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SQLITE DATABASE                             │
│                    (ai_readiness.db)                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Tables:                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │  companies   │  │    users     │  │ assessments  │         │
│  ├──────────────┤  ├──────────────┤  ├──────────────┤         │
│  │ id           │  │ id           │  │ id           │         │
│  │ domain       │◄─┤ company_id   │◄─┤ user_id      │         │
│  │ name         │  │ email        │  │ company_id   │         │
│  │ created_at   │  │ role         │  │ role_type    │         │
│  └──────────────┘  │ is_pe_admin  │  │ month        │         │
│                    └──────────────┘  └──────┬───────┘         │
│                                              │                  │
│  ┌──────────────┐  ┌──────────────────┐    │                  │
│  │ oars_scores  │  │ category_scores  │◄───┘                  │
│  ├──────────────┤  ├──────────────────┤                       │
│  │ company_id   │  │ assessment_id    │                       │
│  │ month        │  │ category_name    │                       │
│  │ overall_oars │  │ score (L0-L4)    │                       │
│  │ builder_avg  │  │ weight           │                       │
│  │ business_avg │  │ evidence_text    │                       │
│  │ manager_avg  │  │ evidence_links   │                       │
│  └──────────────┘  └──────────────────┘                       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow - Assessment Submission

```
1. User fills form ──> 2. JavaScript validation ──> 3. AJAX POST
                                                           │
                                                           ▼
4. Flask receives JSON ──> 5. Create assessment record
                                     │
                                     ▼
6. Insert category scores ──> 7. Compute weighted averages
                                     │
                                     ▼
8. Calculate OARS ──> 9. Store in oars_scores ──> 10. Return success
                                                           │
                                                           ▼
11. Redirect to dashboard ──> 12. Show updated scores
```

## Visualization Pipeline

```
Database Query ──> Python/Plotly ──> JSON ──> JavaScript ──> Interactive Chart
                                                                    │
┌───────────────────────────────────────────────────────────────────┘
│
├──> Heatmap (category × team)
│    • Uses go.Heatmap
│    • Color scale: Viridis (0-4)
│    • Interactive tooltips
│
└──> Trends (time series)
     • Uses go.Scatter
     • Multiple traces (dimensions)
     • Hover mode: unified
```

## Authentication Flow

```
┌────────────┐
│  Register  │
└─────┬──────┘
      │
      ▼
┌─────────────────────────┐
│ Extract email domain    │
│ (e.g., user@acme.com)  │
└─────┬───────────────────┘
      │
      ▼
┌─────────────────────────┐
│ Get or create company   │
│ (domain = acme.com)     │
└─────┬───────────────────┘
      │
      ▼
┌─────────────────────────┐
│ Create user account     │
│ Link to company_id      │
└─────┬───────────────────┘
      │
      ▼
┌────────────┐
│   Login    │
└─────┬──────┘
      │
      ▼
┌─────────────────────────┐
│ Check password hash     │
└─────┬───────────────────┘
      │
      ▼
┌─────────────────────────┐
│ Create session          │
│ Store user_id,          │
│ company_id, role        │
└─────┬───────────────────┘
      │
      ▼
┌────────────┐
│ Dashboard  │
└────────────┘
```

## Scoring Algorithm

```
                         ┌─────────────────┐
                         │ Category Scores │
                         │   (L0-L4)       │
                         └────────┬────────┘
                                  │
                   ┌──────────────┼──────────────┐
                   │              │              │
                   ▼              ▼              ▼
         ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
         │  Builders   │  │  Business   │  │  Managers   │
         │  10 cats    │  │  6 cats     │  │  8 cats     │
         └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
                │                │                │
                │ Apply weights  │ Apply weights  │ Apply weights
                │ (% per cat)    │ (% per cat)    │ (% per cat)
                │                │                │
                ▼                ▼                ▼
         ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
         │ Weighted    │  │ Weighted    │  │ Weighted    │
         │ Avg = X.XX  │  │ Avg = Y.YY  │  │ Avg = Z.ZZ  │
         └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
                │                │                │
                │ × 45%          │ × 30%          │ × 25%
                │                │                │
                └────────────────┼────────────────┘
                                 │
                                 ▼
                         ┌────────────────┐
                         │  OARS Score    │
                         │  (0.00 - 4.00) │
                         └────────────────┘
```

## Technology Stack Layers

```
┌─────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                       │
├─────────────────────────────────────────────────────────────┤
│ • Bootstrap 5.1.3 (UI framework)                            │
│ • Plotly 5.18 (Interactive charts)                          │
│ • Vanilla JavaScript (Form handling, AJAX)                  │
│ • Custom CSS (Branding, responsive design)                  │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     APPLICATION LAYER                        │
├─────────────────────────────────────────────────────────────┤
│ • Flask 3.0 (Web framework)                                 │
│ • Jinja2 (Template engine)                                  │
│ • Werkzeug (Security, routing)                              │
│ • Custom business logic (rubric_config.py)                  │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       DATA LAYER                             │
├─────────────────────────────────────────────────────────────┤
│ • SQLite 3 (Relational database)                            │
│ • SQL Schema (Normalized design)                            │
│ • Indexes (Performance optimization)                        │
│ • File-based storage (Portability)                          │
└─────────────────────────────────────────────────────────────┘
```

## Deployment Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    DEVELOPMENT (Local)                        │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  Developer Machine                                            │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ Anaconda Environment (ai_readiness)                 │    │
│  │ ├── Python 3.10                                     │    │
│  │ ├── Flask dev server (port 5000)                    │    │
│  │ └── SQLite (ai_readiness.db)                        │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                               │
│  Access: http://localhost:5000                                │
│                                                               │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                  PRODUCTION (Self-Hosted)                     │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  Linux Server                                                 │
│  ┌─────────────────────────────────────────────────────┐    │
│  │ Nginx (Reverse Proxy + HTTPS)                       │    │
│  │   ↓                                                  │    │
│  │ Gunicorn (WSGI Server, 4 workers)                   │    │
│  │   ↓                                                  │    │
│  │ Flask Application                                    │    │
│  │   ↓                                                  │    │
│  │ SQLite Database                                      │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                               │
│  Access: https://ai-readiness.company.com                     │
│  Backup: Automated daily db file copy                        │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

## Security Model

```
┌──────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                        │
├──────────────────────────────────────────────────────────┤
│                                                           │
│  1. Authentication                                        │
│     • Password hashing (Werkzeug)                        │
│     • Session cookies (Flask)                            │
│     • No plaintext passwords                             │
│                                                           │
│  2. Authorization                                         │
│     • Role-based access (builder/business/manager/admin) │
│     • Company data segregation                           │
│     • PE admin privilege flag                            │
│                                                           │
│  3. Input Validation                                      │
│     • SQL injection prevention (parameterized queries)   │
│     • XSS protection (Jinja2 auto-escaping)             │
│     • Form validation (client + server)                  │
│                                                           │
│  4. Data Protection                                       │
│     • Company isolation by domain                        │
│     • Session management                                 │
│     • Secure secret key (configurable)                   │
│                                                           │
└──────────────────────────────────────────────────────────┘
```

## Database Schema Relationships

```
companies (1) ──────┬──────> (N) users
                    │
                    └──────> (N) assessments
                    │
                    └──────> (N) oars_scores

users (1) ──────────────────> (N) assessments

assessments (1) ─────────────> (N) category_scores

companies (1) ───────────────> (N) teams (optional)

users (N) ←──────────────────> (N) teams (optional)
              user_teams
```

## Performance Considerations

```
┌─────────────────────────────────────────────────────────────┐
│                   PERFORMANCE OPTIMIZATIONS                  │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Database Level:                                             │
│  • Indexes on company_id, assessment_month                  │
│  • OARS score caching (pre-computed)                        │
│  • Foreign key constraints                                   │
│  • Efficient query design                                    │
│                                                              │
│  Application Level:                                          │
│  • Session-based auth (no DB lookup per request)            │
│  • Static file caching (Bootstrap, Plotly CDN)             │
│  • Minimal template inheritance depth                       │
│  • AJAX for form submission (no full reload)               │
│                                                              │
│  Frontend Level:                                             │
│  • Bootstrap CSS (minified)                                 │
│  • Plotly charts (lazy loaded)                             │
│  • No heavy JavaScript frameworks                          │
│  • Responsive design (mobile-friendly)                     │
│                                                              │
└─────────────────────────────────────────────────────────────┘

Expected Performance:
• Page Load: < 500ms
• Assessment Submit: < 200ms
• Chart Render: < 1s
• Concurrent Users: 100+ (with Gunicorn)
• Database Size: ~1MB per 1000 assessments
```

## Scalability Path

```
Current (SQLite):
├── Up to 100 concurrent users
├── 10-20 companies
├── 1000s of assessments
└── Single server deployment

Scaling to 1000+ users:
├── Migrate to PostgreSQL
├── Add Redis caching
├── Horizontal scaling (multiple app servers)
├── Load balancer (nginx/HAProxy)
└── CDN for static assets

Enterprise Scale:
├── Microservices architecture
├── API layer for integrations
├── Real-time notifications (WebSockets)
├── Advanced analytics (data warehouse)
└── Multi-region deployment
```

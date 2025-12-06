# Quick Start Guide - Mock Assessment Data

## Generate Mock Data

```bash
cd /Users/chadbernick/AI/AI_readiness
python3 generate_mock_assessments.py
```

**What it does:**
- Creates 6 months of historical assessments for all active users
- Generates realistic scores showing improvement over time
- Computes OARS scores for all companies
- Safe to run multiple times (skips existing data)

## Inspect Generated Data

```bash
python3 inspect_mock_data.py
```

**Output includes:**
- User coverage statistics
- Monthly OARS progression
- Company performance comparison
- Role distribution
- Sample evidence text
- Individual improvement trends

## Key SQL Queries

### View OARS Trends
```sql
sqlite3 ai_readiness.db "
SELECT assessment_month,
       ROUND(AVG(overall_oars), 2) as avg_oars
FROM oars_scores
GROUP BY assessment_month
ORDER BY assessment_month;
"
```

### Company Rankings
```sql
sqlite3 ai_readiness.db "
SELECT c.name,
       ROUND(AVG(o.overall_oars), 2) as avg_oars
FROM companies c
JOIN oars_scores o ON c.id = o.company_id
GROUP BY c.id
ORDER BY avg_oars DESC;
"
```

### User Assessment History
```sql
sqlite3 ai_readiness.db "
SELECT u.email,
       a.assessment_month,
       ROUND(AVG(cs.score), 2) as avg_score
FROM users u
JOIN assessments a ON u.id = a.user_id
JOIN category_scores cs ON a.id = cs.assessment_id
WHERE u.email = 'your.email@example.com'
GROUP BY a.assessment_month
ORDER BY a.assessment_month;
"
```

## Quick Stats

```bash
# Total assessments
sqlite3 ai_readiness.db "SELECT COUNT(*) FROM assessments;"

# Users with assessments
sqlite3 ai_readiness.db "SELECT COUNT(DISTINCT user_id) FROM assessments;"

# Average OARS score (current)
sqlite3 ai_readiness.db "
SELECT ROUND(AVG(overall_oars), 2)
FROM oars_scores
WHERE assessment_month = '2025-10';
"
```

## Clear and Regenerate

```bash
# WARNING: This deletes all assessment data!
sqlite3 ai_readiness.db "
DELETE FROM category_scores;
DELETE FROM assessments;
DELETE FROM oars_scores;
"

# Then regenerate
python3 generate_mock_assessments.py
```

## Files

- **generate_mock_assessments.py** - Main generation script
- **inspect_mock_data.py** - Data inspection tool
- **MOCK_DATA_README.md** - Full documentation
- **GENERATION_SUMMARY.md** - Detailed results summary
- **QUICK_START.md** - This file

# Mock Assessment Data Generator

## Overview

The `generate_mock_assessments.py` script generates realistic historical assessment data for the AI Readiness Assessment tool. It creates 6 months of historical assessments for all active users, showing progressive improvement over time.

## Usage

```bash
python3 generate_mock_assessments.py
```

The script is **idempotent** - safe to run multiple times. It will skip assessments that already exist.

## What It Does

1. **Identifies Active Users**: Finds all users with:
   - `system_role='user'` (excludes PE admins and company admins)
   - `status='active'` (excludes disabled users)
   - Valid assessment roles (builder, business_user, manager)

2. **Generates Historical Assessments**: Creates 6 months of assessment data:
   - Months covered: 6 months ago through 1 month ago
   - Each assessment submitted mid-to-late month (day 15-28)
   - Realistic category scores (L0-L4) based on rubric

3. **Realistic Scoring Patterns**:
   - **Progression**: Scores start lower (~1.5 avg) and improve over time (~2.5-3.0 avg)
   - **Company variance**: Some companies perform better than others (±0.4 modifier)
   - **Individual variance**: Each user has unique scoring patterns (±0.3-0.5)
   - **Category variance**: Each category varies around user's base score (±0.8)

4. **Evidence Generation**: Creates appropriate evidence text:
   - Technical evidence for builder categories
   - Process evidence for workflow/documentation
   - Security evidence for safety/privacy categories
   - Business evidence for ROI/impact categories
   - Management evidence for governance/strategy

5. **OARS Computation**: Calculates OARS scores for each company/month:
   - Aggregates category scores by role
   - Applies role-specific weights from rubric
   - Computes overall OARS using dimension weights (45% builder, 30% business, 25% manager)

## Output Example

```
============================================================
MOCK ASSESSMENT DATA GENERATOR
============================================================

Found 27 active users across companies

alice.eng@techstartup.cterminal.com (builder) - Tech Startup Inc
  Created 2025-06: avg score ~1.82
  Created 2025-07: avg score ~2.14
  Created 2025-08: avg score ~2.44
  Created 2025-09: avg score ~2.74
  Created 2025-10: avg score ~2.94
  Skipped 2025-11: already exists

[... more users ...]

============================================================
COMPUTING OARS SCORES
============================================================
Computed Company 4 - 2025-06
Computed Company 4 - 2025-07
[... more companies ...]

============================================================
GENERATION COMPLETE
============================================================

Assessments Created: 66
Assessments Skipped (already existed): 96
OARS Scores Computed: 35

============================================================
STATISTICS
============================================================

Total Assessments: 136
Users with Assessments: 27
Companies with OARS Data: 7

Assessments by Role:
  builder: 56
  business_user: 45
  manager: 35

Average OARS Trend (showing improvement):
  2025-06: 1.03
  2025-07: 1.33
  2025-08: 1.56
  2025-09: 1.86
  2025-10: 2.17
```

## Data Characteristics

### Improvement Over Time
The data shows realistic improvement patterns:
- **June (6 months ago)**: Average scores 1.0-1.5 (early adoption)
- **August (4 months ago)**: Average scores 1.5-2.0 (learning phase)
- **October (2 months ago)**: Average scores 2.0-2.5 (established practices)
- **Current**: Average scores 2.5-3.0 (mature capabilities)

### Company Variance
- Some companies are more advanced (Healthcare Systems, Manufacturing Co)
- Some companies are still developing (Cterminal, Test Company)
- This creates realistic competitive dynamics in the dashboard

### Role Distribution
- **Builders**: 11 users (40% of total)
- **Business Users**: 9 users (33% of total)
- **Managers**: 7 users (26% of total)

## Database Impact

### Tables Modified
- `assessments`: Creates new assessment records
- `category_scores`: Creates category-level scores with evidence
- `oars_scores`: Computes and stores company-level OARS

### Data Integrity
- Uses transactions for atomic operations
- Checks for existing assessments before creating
- Uses `INSERT OR REPLACE` for OARS to handle recalculation

## Customization

### Adjust Time Range
Edit the `main()` function loop:
```python
for month_offset in range(6, 0, -1):  # Change 6 to desired months
```

### Adjust Scoring Ranges
Edit `generate_assessment_for_user()`:
```python
base_score = 1.5 + (progression_factor * 1.5)  # Adjust 1.5 (start) and 1.5 (growth)
```

### Add More Evidence Templates
Edit `EVIDENCE_TEMPLATES` dictionary to add custom evidence text for each category type.

### Modify Company Performance
Edit `get_company_performance_modifier()`:
```python
modifiers = [-0.4, -0.2, 0.0, 0.0, 0.0, 0.2, 0.4]  # Adjust distribution
```

## Dependencies

- Python 3.8+
- SQLite3 (built-in)
- `rubric_config.py` (required for category definitions and weights)
- `ai_readiness.db` (existing database with users and companies)

## Troubleshooting

### No assessments created
- Check that users exist with `system_role='user'` and `status='active'`
- Verify assessment roles are set on user records

### OARS scores not computed
- Ensure assessments were created successfully
- Check that category_scores were inserted for each assessment

### Scores seem unrealistic
- Adjust variance parameters in `generate_assessment_for_user()`
- Modify company performance modifiers
- Check category variance in `create_assessment()`

## Safety Features

1. **Idempotent**: Safe to run multiple times - skips existing data
2. **Transaction-based**: Database operations use transactions
3. **Error handling**: Catches and reports errors without crashing
4. **Data validation**: Ensures scores stay within valid ranges (L0-L4)
5. **No destructive operations**: Never deletes or overwrites existing assessments

## Future Enhancements

Potential improvements:
- Command-line arguments for date ranges
- Configurable progression curves
- Export statistics to JSON/CSV
- Dry-run mode to preview without creating data
- Specific user/company targeting
- Custom evidence text from templates file

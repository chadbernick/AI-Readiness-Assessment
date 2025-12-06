# Migration Checklist - Old to New Design

## Before You Begin

1. **Backup Current Files**
   - [ ] Copy `/Users/chadbernick/AI/AI_readiness/static/css/style.css` to `style.css.backup`
   - [ ] Copy `/Users/chadbernick/AI/AI_readiness/templates/` to `templates_backup/`
   - [ ] Commit current state to git (or create backup)

2. **Review Current State**
   - [ ] Document current color scheme
   - [ ] List all custom modifications
   - [ ] Note any third-party integrations
   - [ ] Screenshot current pages for reference

## Phase 1: CSS Migration (Low Risk)

### Step 1: Add New Stylesheet
**Time: 2 minutes | Risk: None**

- [ ] Confirm `modern-style.css` exists at `/Users/chadbernick/AI/AI_readiness/static/css/modern-style.css`
- [ ] Test file is accessible via browser (visit: `http://localhost:5000/static/css/modern-style.css`)

### Step 2: Update Base Template
**Time: 5 minutes | Risk: Low | Reversible: Yes**

File: `/Users/chadbernick/AI/AI_readiness/templates/base.html`

- [ ] Line 8: Change stylesheet reference
  ```html
  <!-- OLD -->
  <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">

  <!-- NEW -->
  <link rel="stylesheet" href="{{ url_for('static', filename='css/modern-style.css') }}">
  ```

- [ ] Line 12: Update navbar class
  ```html
  <!-- OLD -->
  <nav class="navbar navbar-expand-lg navbar-dark bg-primary">

  <!-- NEW -->
  <nav class="navbar navbar-expand-lg">
  ```

- [ ] Save and refresh browser
- [ ] Verify navigation looks correct (dark theme, gradient brand)

**Rollback**: Revert lines 8 and 12 to original

### Step 3: Quick Visual Check
**Time: 5 minutes**

Visit each page and verify:
- [ ] Dashboard loads without errors
- [ ] Assessment form displays correctly
- [ ] Navigation is visible and functional
- [ ] No console errors in browser DevTools
- [ ] Mobile view works (test with DevTools)

**If issues:** Rollback Step 2 changes, review console errors

## Phase 2: Dashboard Enhancement (Medium Risk)

### Step 4: Backup Dashboard Template
**Time: 1 minute | Risk: None**

```bash
cp /Users/chadbernick/AI/AI_readiness/templates/dashboard.html \
   /Users/chadbernick/AI/AI_readiness/templates/dashboard.html.backup
```

### Step 5: Add SVG Gradients
**Time: 5 minutes | Risk: Low**

File: `/Users/chadbernick/AI/AI_readiness/templates/dashboard.html`

- [ ] Add after `{% block content %}` (around line 6):
  ```html
  <!-- SVG Gradient Definitions -->
  <svg class="svg-gradients" style="position: absolute; width: 0; height: 0;">
    <defs>
      <linearGradient id="gradient-purple" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#7c3aed"/>
        <stop offset="100%" style="stop-color:#ff1b6b"/>
      </linearGradient>
      <linearGradient id="gradient-blue" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#0ea5e9"/>
        <stop offset="100%" style="stop-color:#06b6d4"/>
      </linearGradient>
      <linearGradient id="gradient-green" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#10b981"/>
        <stop offset="100%" style="stop-color:#06b6d4"/>
      </linearGradient>
      <linearGradient id="gradient-pink" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#ff1b6b"/>
        <stop offset="100%" style="stop-color:#ff6b9d"/>
      </linearGradient>
    </defs>
  </svg>
  ```

- [ ] Test: Refresh dashboard, check console for errors

**Rollback**: Remove added SVG block

### Step 6: Update Page Header
**Time: 3 minutes | Risk: Low**

File: `/Users/chadbernick/AI/AI_readiness/templates/dashboard.html`

Find lines 6-11, replace with:
```html
<!-- Page Header -->
<div class="mb-8">
  <h1 class="text-gradient">{{ company[0] }}</h1>
  <p class="text-secondary">Domain: {{ company[1] }}</p>
</div>
```

- [ ] Test: Refresh, verify company name has gradient effect

### Step 7: Convert to Metric Cards (Optional - High Impact)
**Time: 15 minutes | Risk: Medium | Visual: High**

This step creates the modern metric card layout. You can skip for now and do later.

Replace the "Take Assessment" section (lines 13-34) with:
```html
<!-- Key Metrics Grid -->
<div class="dashboard-grid-4 mb-8">
  <!-- Overall OARS Score -->
  <div class="metric-card gradient-purple">
    <div class="metric-value">{{ "%.1f"|format(oars_history[0][1]) if oars_history else "N/A" }}</div>
    <div class="metric-label">Overall OARS</div>
  </div>

  <!-- Builder Average -->
  <div class="metric-card gradient-blue">
    <div class="metric-value">{{ "%.1f"|format(builder_avg) if builder_avg else "N/A" }}</div>
    <div class="metric-label">Builder Avg</div>
  </div>

  <!-- Business User Average -->
  <div class="metric-card gradient-green">
    <div class="metric-value">{{ "%.1f"|format(business_avg) if business_avg else "N/A" }}</div>
    <div class="metric-label">Business User Avg</div>
  </div>

  <!-- Manager Average -->
  <div class="metric-card gradient-orange">
    <div class="metric-value">{{ "%.1f"|format(manager_avg) if manager_avg else "N/A" }}</div>
    <div class="metric-label">Manager Avg</div>
  </div>
</div>

<!-- Take Assessment Card -->
<div class="card mb-8">
  <div class="card-header">
    <h5>Take Assessment</h5>
  </div>
  <div class="card-body">
    <p class="text-secondary mb-4">Complete your monthly assessment</p>
    <div class="d-grid gap-2">
      <a href="{{ url_for('new_assessment', role_type='builder') }}" class="btn btn-outline-primary">
        Builder Assessment
      </a>
      <a href="{{ url_for('new_assessment', role_type='business_user') }}" class="btn btn-outline-success">
        Business User Assessment
      </a>
      <a href="{{ url_for('new_assessment', role_type='manager') }}" class="btn btn-outline-warning">
        Manager Assessment
      </a>
    </div>
  </div>
</div>
```

- [ ] Backend change needed: Add `builder_avg`, `business_avg`, `manager_avg` to dashboard route
- [ ] Test: Verify metrics display correctly
- [ ] Test: Mobile view (should stack vertically)

**Rollback**: Restore from `dashboard.html.backup`

### Step 8: Add Circular Progress (Optional - Advanced)
**Time: 20 minutes | Risk: Medium | Visual: High**

See `/Users/chadbernick/AI/AI_readiness/templates/examples/modern_dashboard.html` lines 96-134 for example.

- [ ] Add circular progress for each role type
- [ ] Calculate stroke-dashoffset: `534 * (1 - (score / 4))`
- [ ] Test on desktop and mobile
- [ ] Verify animation works

**Rollback**: Skip this section if issues arise

## Phase 3: Wizard Assessment (High Impact)

### Step 9: Backup Assessment Template
**Time: 1 minute | Risk: None**

```bash
cp /Users/chadbernick/AI/AI_readiness/templates/assessment_form.html \
   /Users/chadbernick/AI/AI_readiness/templates/assessment_form.html.backup
```

### Step 10: Create Wizard Template
**Time: 5 minutes | Risk: Low**

- [ ] Copy example to templates directory:
  ```bash
  cp /Users/chadbernick/AI/AI_readiness/templates/examples/wizard_assessment.html \
     /Users/chadbernick/AI/AI_readiness/templates/wizard_assessment.html
  ```

### Step 11: Update Route to Use Wizard
**Time: 3 minutes | Risk: Low**

File: `/Users/chadbernick/AI/AI_readiness/app.py`

Find `new_assessment` route, change template:
```python
# OLD
return render_template('assessment_form.html', ...)

# NEW
return render_template('wizard_assessment.html', ...)
```

- [ ] Save app.py
- [ ] Restart Flask server
- [ ] Test wizard: Start new assessment
- [ ] Verify progress bar works
- [ ] Test Previous/Next buttons
- [ ] Test form submission

**Rollback**: Change back to `assessment_form.html` and restart server

### Step 12: Test Wizard Features
**Time: 10 minutes**

- [ ] Start assessment, select options
- [ ] Click "Next" - verify advance to next question
- [ ] Click "Previous" - verify return to previous
- [ ] Refresh page - verify answers preserved (sessionStorage)
- [ ] Complete assessment - verify submission works
- [ ] Check dashboard for submitted data

**If issues:**
- Check browser console for JavaScript errors
- Verify categories match between Python and template
- Test in different browser

## Phase 4: Polish & Refinement

### Step 13: Update Table Styling
**Time: 2 minutes | Risk: None**

Find all `<table class="table">` and add `table-striped`:
```html
<table class="table table-striped">
```

Files to update:
- [ ] dashboard.html
- [ ] trends.html
- [ ] heatmap.html
- [ ] admin_companies.html
- [ ] admin_company_detail.html

### Step 14: Update Alert Messages
**Time: 3 minutes | Risk: None**

Find flash message alerts and ensure correct classes:
- `alert-success` - Green success messages
- `alert-warning` - Yellow warnings
- `alert-danger` or `alert-error` - Red errors
- `alert-info` - Blue information

Base template already handles this, but verify in templates.

### Step 15: Test All Pages
**Time: 15 minutes**

Visit and verify each page works:
- [ ] `/` - Home/Index
- [ ] `/login` - Login page
- [ ] `/register` - Registration
- [ ] `/dashboard` - Dashboard
- [ ] `/assessment/builder` - Builder assessment
- [ ] `/assessment/business_user` - Business User assessment
- [ ] `/assessment/manager` - Manager assessment
- [ ] `/trends` - Trends page
- [ ] `/heatmap/builder` - Heatmap
- [ ] `/admin/companies` - Admin view (if applicable)

### Step 16: Accessibility Testing
**Time: 10 minutes**

- [ ] Tab through all pages with keyboard only
- [ ] Verify focus indicators are visible
- [ ] Test with screen reader (macOS VoiceOver: Cmd+F5)
- [ ] Check color contrast with browser DevTools
- [ ] Run Lighthouse audit (aim for 90+ accessibility)

### Step 17: Responsive Testing
**Time: 10 minutes**

Test at breakpoints:
- [ ] Mobile: 375px width (iPhone SE)
- [ ] Mobile: 390px width (iPhone 12)
- [ ] Tablet: 768px width (iPad)
- [ ] Desktop: 1280px width
- [ ] Large: 1920px width

Verify:
- [ ] Grids stack correctly
- [ ] Text remains readable
- [ ] Buttons are tappable (min 44x44px)
- [ ] No horizontal scroll

### Step 18: Browser Testing
**Time: 15 minutes**

Test in:
- [ ] Chrome/Edge (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Mobile Safari (iOS)
- [ ] Chrome Mobile (Android)

Verify:
- [ ] Gradients render correctly
- [ ] Animations work smoothly
- [ ] Forms submit properly
- [ ] No console errors

## Phase 5: Optional Enhancements

### Enhancement 1: Add Loading States
**Time: 20 minutes | Risk: Low**

Create skeleton screens for async content:
```html
<div class="metric-card">
  <div class="pulse" style="width: 60px; height: 48px; background: var(--color-bg-tertiary); border-radius: 8px;"></div>
  <div class="pulse mt-2" style="width: 80px; height: 12px; background: var(--color-bg-tertiary); border-radius: 4px;"></div>
</div>
```

### Enhancement 2: Add Tooltips
**Time: 30 minutes | Risk: Low**

Use native `title` attribute or add custom tooltip component for:
- Weight percentages
- Level descriptions
- Evidence examples

### Enhancement 3: Add Charts with Matching Style
**Time: 60 minutes | Risk: Medium**

Update Plotly charts to match design:
```javascript
const layout = {
  paper_bgcolor: '#1c2347',
  plot_bgcolor: '#0a0e27',
  font: { color: '#ffffff' },
  // ... more config
};
```

### Enhancement 4: Add Export/Print Styling
**Time: 20 minutes | Risk: Low**

Print styles are included, but test:
- [ ] Print preview looks good
- [ ] Data is readable
- [ ] No broken layouts

## Final Checklist

### Functionality
- [ ] All forms submit correctly
- [ ] Wizard saves progress
- [ ] Dashboard shows correct data
- [ ] Navigation works
- [ ] Logout works
- [ ] Flash messages appear

### Visual Design
- [ ] Colors match design system
- [ ] Typography is consistent
- [ ] Spacing follows 8px grid
- [ ] Gradients render correctly
- [ ] Hover effects work
- [ ] Animations are smooth

### Accessibility
- [ ] Keyboard navigation works
- [ ] Focus indicators visible
- [ ] Color contrast passes AA
- [ ] Screen reader friendly
- [ ] ARIA labels present
- [ ] Form labels associated

### Performance
- [ ] Pages load quickly (<3s)
- [ ] No layout shift (CLS <0.1)
- [ ] Animations don't lag
- [ ] Mobile performs well
- [ ] No console errors

### Responsive
- [ ] Mobile view works (320px+)
- [ ] Tablet view works (768px+)
- [ ] Desktop view works (1024px+)
- [ ] No horizontal scroll
- [ ] Touch targets adequate (44x44px)

### Browser Compatibility
- [ ] Chrome works
- [ ] Firefox works
- [ ] Safari works
- [ ] Mobile Safari works
- [ ] Edge works

## Rollback Plan

If you need to revert all changes:

### Quick Rollback (5 minutes)
```bash
# Restore old stylesheet
cp /Users/chadbernick/AI/AI_readiness/static/css/style.css.backup \
   /Users/chadbernick/AI/AI_readiness/static/css/style.css

# Restore templates
cp -r /Users/chadbernick/AI/AI_readiness/templates_backup/* \
      /Users/chadbernick/AI/AI_readiness/templates/

# Restart server
# Ctrl+C then re-run Flask
```

### Git Rollback
```bash
# If using git
git checkout -- .
git clean -fd
```

## Post-Migration

### Documentation
- [ ] Update README with new design info
- [ ] Document any custom modifications
- [ ] Create style guide for team
- [ ] Add screenshots to docs

### Team Training
- [ ] Demo new wizard interface
- [ ] Explain design tokens
- [ ] Show how to modify colors
- [ ] Review accessibility requirements

### Monitoring
- [ ] Check error logs for issues
- [ ] Monitor user feedback
- [ ] Track load times
- [ ] Watch for browser issues

## Troubleshooting Guide

### Issue: Gradients not showing
**Solution:** Check browser support, add fallback colors

### Issue: Wizard not advancing
**Solution:** Check JavaScript console, verify category names match

### Issue: Layout broken on mobile
**Solution:** Check viewport meta tag, test grid classes

### Issue: Circular progress not rendering
**Solution:** Verify SVG gradients are defined, check stroke-dasharray calc

### Issue: Form submission fails
**Solution:** Check AJAX endpoint, verify JSON format, check CSRF tokens

### Issue: Colors look wrong
**Solution:** Clear browser cache, check CSS file loaded, verify variable names

## Success Metrics

After migration, you should see:

### User Experience
- Faster task completion (wizard vs long form)
- Fewer abandoned assessments
- Higher user satisfaction scores
- More engagement with dashboard

### Technical
- Lighthouse score >90
- No accessibility violations
- <3s page load time
- <0.1 CLS score

### Business
- More completed assessments
- Better data quality (evidence provided)
- Increased user retention
- Positive stakeholder feedback

## Timeline Estimate

### Minimum (Core Features Only)
- Phase 1: 15 minutes
- Phase 2 (Steps 4-6): 10 minutes
- Phase 3 (Wizard): 20 minutes
- Phase 4 (Testing): 30 minutes
**Total: ~1.5 hours**

### Recommended (With Metric Cards)
- Phase 1: 15 minutes
- Phase 2 (All steps): 30 minutes
- Phase 3 (Wizard): 20 minutes
- Phase 4 (Full testing): 45 minutes
**Total: ~2 hours**

### Full (All Enhancements)
- Phase 1-4: 2 hours
- Phase 5: 2 hours
- Documentation: 1 hour
**Total: ~5 hours**

## Support Resources

- **Design System**: `/Users/chadbernick/AI/AI_readiness/DESIGN_SYSTEM.md`
- **Implementation Guide**: `/Users/chadbernick/AI/AI_readiness/IMPLEMENTATION_GUIDE.md`
- **Component Showcase**: `/Users/chadbernick/AI/AI_readiness/COMPONENT_SHOWCASE.md`
- **Example Templates**: `/Users/chadbernick/AI/AI_readiness/templates/examples/`
- **CSS File**: `/Users/chadbernick/AI/AI_readiness/static/css/modern-style.css`

## Notes

- Take your time with each phase
- Test thoroughly before moving forward
- Keep backups of working states
- Document any issues encountered
- Celebrate small wins!

Good luck with the migration! The new design will provide a much better user experience.

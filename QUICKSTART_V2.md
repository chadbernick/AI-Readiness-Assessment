# Quick Start Guide - V2

## 🚀 Get Started in 3 Minutes

### 1. Set Up Test Data (Optional but Recommended)

```bash
# Add CTerminal PE admin users and portfolio companies
python add_cterminal_users.py
```

This creates:
- 2 PE admins at cterminal.com
- 3 portfolio companies with subdomains
- 6 users across portfolio companies
- All with password: `password123`

### 2. Start the Application

```bash
python app.py
```

Open browser to: `http://localhost:5000`

### 3. Test New Features

## 🧙 Feature 1: Wizard Assessment

**Steps:**
1. Log in with: `john.builder@acmecorp.cterminal.com` / `password123`
2. Click "🧙 Builder Wizard" button on dashboard
3. Answer questions one at a time:
   - Select an option (auto-advances)
   - Or use arrow keys to navigate
4. Watch progress bar fill
5. Submit at the end

**What You'll See:**
- Beautiful dark theme with gradient colors
- Level badges (L0-L4) color-coded
- One question per screen
- Auto-save every 5 seconds
- Smooth animations

**Result:**
- Your L0-L4 scores calculated automatically
- Saved just like self-select assessments
- Appears in dashboard history

## 🏢 Feature 2: CTerminal PE Admin

**Steps:**
1. Log out
2. Log in as: `sarah.admin@cterminal.com` / `password123`
3. Notice "All Companies" in navigation
4. Click "All Companies"

**What You'll See:**
- Companies grouped by domain (cterminal.com)
- Subdomain badges for portfolio companies:
  - acmecorp.cterminal.com
  - techstartup.cterminal.com
  - manufacturing.cterminal.com
- OARS scores for each company
- Grouped view by parent domain

**Try:**
- Click into any company for details
- View OARS trends over time
- Compare companies side-by-side

## 🎨 Feature 3: Modern Dark Theme

Already enabled in wizard! To apply everywhere:

**Option A: Use Examples**
Templates in `templates/examples/` show modern design

**Option B: Update Base Template**
Edit `templates/base.html`:

```html
<!-- Change this line -->
<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">

<!-- To this -->
<link rel="stylesheet" href="{{ url_for('static', filename='css/modern-style.css') }}">
```

## Comparison: Wizard vs Self-Select

### Wizard Mode (Recommended)
- ⏱️ **15-20 minutes**
- ❓ **Answer specific questions**
- 🤖 **Auto-calculated scores**
- ✅ **Consistent results**
- 📱 **Beautiful mobile UI**

### Self-Select Mode (Advanced)
- ⏱️ **30-45 minutes**
- 🎯 **Direct L0-L4 selection**
- 📝 **Manual evidence entry**
- 🔍 **Requires rubric knowledge**
- 📄 **Traditional form**

## Test Both Modes

1. **Take Builder Wizard**
   - Use wizard for Builders role
   - Note completion time

2. **Take Business User Self-Select**
   - Use traditional form
   - Compare experience

3. **View Dashboard**
   - See both assessments
   - Scores calculated the same way

## Keyboard Shortcuts (Wizard)

- `→` Next question (if answered)
- `←` Previous question
- `1-5` Select option 1-5
- `Enter` Submit (on last question)

## Common Questions

**Q: Which mode should I use?**
A: Wizard for most users. Self-select if you know your exact levels.

**Q: Can I switch modes mid-assessment?**
A: No, but you can abandon wizard and start self-select (progress not saved).

**Q: Does wizard support evidence?**
A: Limited. Shows "Calculated from N questions". Use self-select for detailed evidence.

**Q: Can cterminal.com users see ALL companies?**
A: Yes! Anyone with @cterminal.com gets full portfolio visibility.

**Q: How do I create subdomains?**
A: Just register users with @company.cterminal.com email.

## Sample Workflow

### For Portfolio Company Employee

1. Register with work email (e.g., `user@acmecorp.cterminal.com`)
2. Take wizard assessment monthly
3. View personal dashboard
4. Track improvement over time

### For PE Admin

1. Register with `@cterminal.com` email
2. Automatically get admin access
3. View "All Companies" dashboard
4. Monitor portfolio OARS scores
5. Click into companies for details
6. Track trends month-over-month

## File Overview

**New Files:**
- `assessment_questions.py` - 58 questions for wizard
- `templates/wizard_assessment.html` - Wizard UI
- `add_cterminal_users.py` - Test data script
- `static/css/modern-style.css` - Dark theme
- `UPDATES_V2.md` - Feature documentation
- `V2_COMPLETE.md` - Implementation guide

**Updated Files:**
- `app.py` - Wizard routes + PE admin logic
- `templates/dashboard.html` - Dual mode buttons
- `templates/admin_companies.html` - Subdomain grouping

## Next Steps

1. ✅ Test wizard assessment
2. ✅ Test PE admin view
3. ✅ Compare to self-select mode
4. ✅ Review documentation
5. 📊 Deploy to production

## Troubleshooting

**Wizard doesn't load:**
- Check `assessment_questions.py` exists
- Verify import in `app.py`

**PE admin not working:**
- Confirm @cterminal.com email
- Check session has `user_domain`

**Modern theme missing:**
- Verify `modern-style.css` exists
- Update template CSS reference

**Questions missing:**
- Refresh browser cache
- Check console for JavaScript errors

## Full Documentation

- `UPDATES_V2.md` - Feature overview
- `V2_COMPLETE.md` - Complete implementation guide
- `DESIGN_SYSTEM.md` - UI/UX design tokens
- `IMPLEMENTATION_GUIDE.md` - Integration steps

---

**Ready to go! Try the wizard now:**
`http://localhost:5000` → Login → Click "🧙 Builder Wizard"

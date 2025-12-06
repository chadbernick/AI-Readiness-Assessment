# AI Readiness Assessment V2 - Dark Mode Setup Guide

## 🌙 What's New

### Dark Mode by Default
- Modern dark theme inspired by your dash_example.png
- Automatic for all users
- Light/Dark toggle in user profile
- Beautiful gradients and color coding

### Enhanced Features
- 6 portfolio companies with subdomains
- 28 sample users
- 6 months of historical data
- Theme preferences per user

## 🚀 Quick Setup (3 Steps)

### Step 1: Apply Schema Updates & Generate Data

```bash
# This will:
# - Add theme preference column to database
# - Create 6 cterminal.com portfolio companies
# - Create 28 users (builders, business users, managers)
# - Generate 6 months of assessment history
python comprehensive_sample_data.py
```

**Press Enter when prompted to proceed**

### Step 2: Start the Application

```bash
python app.py
```

### Step 3: Test Dark Mode UI

Open browser to: `http://localhost:5000`

**Login with any account:**
- `sarah.admin@cterminal.com` / `password123` (PE Admin)
- `john.builder@acmecorp.cterminal.com` / `password123` (Builder)
- `alice.eng@techstartup.cterminal.com` / `password123` (Builder)

## 🎨 Theme Features

### Dark Mode (Default)
- Dark navy background (#0a0e27)
- Vibrant purple-pink gradients
- Cyan, teal, orange accents
- Level badges: L0(red) → L4(purple)
- Modern metric cards
- Circular progress indicators

### Light Mode (Optional)
- Classic white background
- Bootstrap blue accents
- Professional clean design
- Available via Profile settings

### Toggle Theme
1. Click **Profile** in navigation
2. Select **Light Mode** or **Dark Mode**
3. Click **Save Preferences**
4. Theme changes immediately!

## 📊 Sample Data Overview

### 6 Portfolio Companies

1. **CTerminal Partners** (cterminal.com) - PE Firm
   - 2 PE Admins

2. **Acme Corporation** (acmecorp.cterminal.com)
   - 5 users (2 builders, 2 business users, 1 manager)

3. **Tech Startup Inc** (techstartup.cterminal.com)
   - 5 users (2 builders, 2 business users, 1 manager)

4. **Manufacturing Co** (manufacturing.cterminal.com)
   - 5 users (2 builders, 2 business users, 1 manager)

5. **FinTech Solutions** (fintech.cterminal.com)
   - 4 users (2 builders, 1 business user, 1 manager)

6. **Healthcare Systems** (healthcare.cterminal.com)
   - 4 users (2 builders, 1 business user, 1 manager)

### 6 Months of Data

Each user has assessments for:
- Month 1 (6 months ago): Lower scores (avg ~1.5)
- Month 2: Slight improvement
- Month 3: Continued progress
- Month 4: Approaching practitioner level
- Month 5: Solid practitioner scores
- Month 6 (current): Best scores (avg ~3.0-3.5)

This shows realistic improvement over time!

## 🔑 All Login Credentials

**Password for ALL accounts: `password123`**

### PE Admins (cterminal.com)
- sarah.admin@cterminal.com
- michael.pe@cterminal.com

### Acme Corp (acmecorp.cterminal.com)
- john.builder@acmecorp.cterminal.com (Builder)
- jane.analyst@acmecorp.cterminal.com (Business User, Light Mode)
- bob.manager@acmecorp.cterminal.com (Manager)
- emily.builder@acmecorp.cterminal.com (Builder)
- chris.ops@acmecorp.cterminal.com (Business User)

### Tech Startup (techstartup.cterminal.com)
- alice.eng@techstartup.cterminal.com (Builder)
- david.ops@techstartup.cterminal.com (Business User, Light Mode)
- emma.lead@techstartup.cterminal.com (Manager)
- frank.builder@techstartup.cterminal.com (Builder)
- grace.analyst@techstartup.cterminal.com (Business User)

### Manufacturing (manufacturing.cterminal.com)
- carlos.manager@manufacturing.cterminal.com (Manager)
- diana.builder@manufacturing.cterminal.com (Builder, Light Mode)
- ethan.ops@manufacturing.cterminal.com (Business User)
- fiona.builder@manufacturing.cterminal.com (Builder)
- george.analyst@manufacturing.cterminal.com (Business User)

### FinTech (fintech.cterminal.com)
- henry.cto@fintech.cterminal.com (Manager)
- iris.eng@fintech.cterminal.com (Builder)
- jack.builder@fintech.cterminal.com (Builder, Light Mode)
- kate.analyst@fintech.cterminal.com (Business User)

### Healthcare (healthcare.cterminal.com)
- laura.vp@healthcare.cterminal.com (Manager)
- mark.builder@healthcare.cterminal.com (Builder)
- nina.ops@healthcare.cterminal.com (Business User)
- oscar.eng@healthcare.cterminal.com (Builder, Light Mode)

## ✨ What to Test

### 1. Dark Mode UI
- ✅ Login with any account
- ✅ See modern dark theme
- ✅ Purple/pink gradients
- ✅ Color-coded level badges

### 2. Theme Toggle
- ✅ Click **Profile** in nav
- ✅ Select **Light Mode**
- ✅ Click **Save Preferences**
- ✅ Page reloads with light theme
- ✅ Switch back to **Dark Mode**

### 3. Wizard Assessment
- ✅ Go to Dashboard
- ✅ Click **🧙 Builder Wizard**
- ✅ Answer questions
- ✅ See beautiful dark theme
- ✅ Level badges (L0-L4)
- ✅ Progress bar

### 4. Trend Visualization
- ✅ Click **Trends**
- ✅ See 6 months of data
- ✅ Improvement over time
- ✅ All dimensions tracked

### 5. PE Admin View
- ✅ Login as sarah.admin@cterminal.com
- ✅ Click **All Companies**
- ✅ See grouped subdomains
- ✅ View by company
- ✅ Click into company details

### 6. Heatmaps
- ✅ Go to Dashboard
- ✅ Click **Builder Heatmap**
- ✅ See category scores by team
- ✅ Color-coded visualization

## 🎯 Testing Scenarios

### Scenario 1: PE Admin Portfolio View
```
Login: sarah.admin@cterminal.com / password123
Navigate: All Companies
Result: See 6 companies grouped by cterminal.com
        Each with 6 months of OARS scores
```

### Scenario 2: Company Employee View
```
Login: john.builder@acmecorp.cterminal.com / password123
Navigate: Dashboard
Result: See Acme Corp data only
        6 months of trend data
        Recent assessments
```

### Scenario 3: Theme Switching
```
Login: Any account
Navigate: Profile
Action: Toggle between Light/Dark
Result: Theme changes immediately
        Preference saved to database
```

### Scenario 4: Wizard Assessment
```
Login: Any account
Navigate: Dashboard → 🧙 Builder Wizard
Action: Answer 30 questions
Result: Auto-calculated L0-L4 scores
        Beautiful dark theme UI
```

## 🔧 Customization

### Change Default Theme
Edit `templates/base.html` line 8:
```html
{% if session.get('theme', 'dark') == 'dark' %}
                            ↑ Change to 'light' for light default
```

### Modify Color Scheme
Edit `static/css/modern-style.css`:
```css
--color-bg-primary: #0a0e27;  /* Main background */
--color-accent-primary: #8b5cf6;  /* Purple accent */
--gradient-purple-pink: linear-gradient(...);  /* Main gradient */
```

### Add More Sample Users
Edit `comprehensive_sample_data.py`:
- Add to `users_data` list
- Follow existing pattern
- Run script again

## 📈 Data Insights

### Company Performance (Current Month)
- **Tech Startup**: Highest OARS (~3.2) - Fast-growing startup
- **FinTech**: High OARS (~3.1) - Tech-forward
- **Acme Corp**: Medium OARS (~2.8) - Steady improvement
- **Healthcare**: Medium OARS (~2.7) - Cautious but solid
- **Manufacturing**: Lower OARS (~2.5) - Traditional, improving

### Trends Over 6 Months
All companies show consistent improvement:
- Month 1: ~1.5-2.0 (Novice level)
- Month 6: ~2.5-3.5 (Practitioner to Advanced)

## 🐛 Troubleshooting

### Dark Mode Not Showing
1. Clear browser cache (Ctrl+Shift+Delete)
2. Check `modern-style.css` exists in `static/css/`
3. Verify `base.html` references correct CSS
4. Check browser console for errors

### Schema Error
```bash
# If you see "no such column: theme"
python comprehensive_sample_data.py
# This will auto-apply schema updates
```

### No Sample Data
```bash
# Re-run comprehensive data generator
python comprehensive_sample_data.py
```

### Theme Not Saving
1. Check database has `theme` column
2. Run: `sqlite3 ai_readiness.db "PRAGMA table_info(users)"`
3. Should see `theme` column

## 📚 Documentation

- **Features**: `UPDATES_V2.md`
- **Implementation**: `V2_COMPLETE.md`
- **Quick Start**: `QUICKSTART_V2.md`
- **Design System**: `DESIGN_SYSTEM.md`

## 🎉 Success Checklist

- [ ] Run `python comprehensive_sample_data.py`
- [ ] Start app: `python app.py`
- [ ] Login and see dark mode UI
- [ ] Test theme toggle in Profile
- [ ] View 6 months of trends
- [ ] Check PE admin portfolio view
- [ ] Try wizard assessment
- [ ] View heatmaps

## 🚀 Next Steps

1. **Customize Colors**: Edit `modern-style.css`
2. **Add Users**: Modify `comprehensive_sample_data.py`
3. **Deploy**: Follow `README.md` deployment section
4. **Train Users**: Share QUICKSTART_V2.md

---

**Default Theme**: 🌙 Dark Mode
**Theme Toggle**: ✅ Available in Profile
**Sample Data**: 📊 6 months, 6 companies, 28 users
**Ready to Use**: 🎯 Yes!

Enjoy your modern dark mode AI Readiness Assessment! 🎨

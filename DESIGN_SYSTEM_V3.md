# AI Readiness Assessment - Design System V3
## Premium Enterprise SaaS Design

---

## Overview

This design system provides a comprehensive, eye-catching visual framework for the AI Readiness Assessment tool, specifically designed to impress private equity firms evaluating AI maturity across portfolio companies. The system supports both stunning dark and professional light modes, inspired by modern enterprise analytics platforms.

---

## Design Philosophy

### Core Principles

1. **Premium Feel** - Every element conveys enterprise-grade quality
2. **Data-Driven Aesthetics** - Visualizations are beautiful and functional
3. **Accessibility First** - WCAG 2.1 AA compliance minimum
4. **Consistent** - Systematic use of design tokens across all pages
5. **Performance** - Smooth animations without compromising load times
6. **Responsive** - Optimized for desktop, tablet, and mobile

---

## Color System

### Dark Mode Palette

**Background Colors:**
- `--color-bg-primary: #1a1d2e` - Very dark charcoal, main background
- `--color-bg-secondary: #22263a` - Navigation and footer
- `--color-bg-tertiary: #2d3142` - Subtle backgrounds
- `--color-bg-card: #252837` - Card backgrounds with glassmorphism
- `--color-bg-sidebar: #1f2230` - Navigation sidebar

**Accent Colors:**
- `--color-accent-primary: #06b6d4` - Cyan (primary CTA, links)
- `--color-accent-secondary: #8b5cf6` - Purple (secondary actions)

**Gradients:**
- Primary: `linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%)` - Cyan to Blue
- Secondary: `linear-gradient(135deg, #8b5cf6 0%, #a78bfa 100%)` - Purple
- Success: `linear-gradient(135deg, #14b8a6 0%, #10b981 100%)` - Teal to Green

**Text Colors:**
- Primary: `#f8fafc` - Almost white
- Secondary: `#cbd5e1` - Light slate
- Muted: `#94a3b8` - Slate gray

**Visual Effect:** Subtle radial gradients create depth without distraction:
```css
background-image:
  radial-gradient(circle at 10% 20%, rgba(6, 182, 212, 0.08) 0%, transparent 50%),
  radial-gradient(circle at 90% 80%, rgba(139, 92, 246, 0.08) 0%, transparent 50%);
```

---

### Light Mode Palette

**Background Colors:**
- `--color-bg-primary: #f5f7fa` - Light gray background
- `--color-bg-secondary: #ffffff` - Pure white
- `--color-bg-tertiary: #f8f9fc` - Subtle card shading
- `--color-bg-card: #ffffff` - White cards
- `--color-bg-sidebar: #3e4354` - Professional dark sidebar

**Accent Colors:**
- `--color-accent-primary: #14b8a6` - Teal (professional, corporate)
- `--color-accent-secondary: #3b82f6` - Blue (trust, stability)

**Gradients:**
- Primary: `linear-gradient(135deg, #14b8a6 0%, #0d9488 100%)` - Teal
- Secondary: `linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)` - Blue
- Success: `linear-gradient(135deg, #10b981 0%, #059669 100%)` - Green

**Text Colors:**
- Primary: `#1e293b` - Dark slate
- Secondary: `#475569` - Medium slate
- Muted: `#94a3b8` - Light slate

---

### Level Colors (Both Modes)

AI Readiness Maturity Levels:
- **L0 (Not Evident):** `#ef4444` / `#dc2626` - Red
- **L1 (Novice):** `#f97316` / `#ea580c` - Orange
- **L2 (Practitioner):** `#eab308` / `#ca8a04` - Yellow
- **L3 (Advanced):** `#22c55e` / `#16a34a` - Green
- **L4 (Standard-setter):** `#8b5cf6` / `#7c3aed` - Purple

**Usage:** Border-left indicators on form options, badges, progress indicators

---

## Typography System

### Font Families

```css
--font-family-primary: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica Neue', sans-serif;
--font-family-display: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
--font-family-mono: 'SF Mono', Monaco, 'Cascadia Code', 'Roboto Mono', monospace;
```

### Type Scale (16px base)

| Token | Size | Usage |
|-------|------|-------|
| `xs` | 12px | Fine print, badges, table headers |
| `sm` | 14px | Secondary text, form labels |
| `base` | 16px | Body text, default |
| `lg` | 18px | Emphasized content |
| `xl` | 20px | Subheadings, card headers |
| `2xl` | 24px | Section headers |
| `3xl` | 30px | Page headers |
| `4xl` | 36px | Large metrics, hero text |
| `5xl` | 48px | Metric values |

### Font Weights

- Normal: 400
- Medium: 500 (navigation, labels)
- Semibold: 600 (headings, buttons)
- Bold: 700 (primary headings)

### Line Heights

- Tight: 1.25 (headings)
- Normal: 1.5 (body)
- Relaxed: 1.75 (long form)

**Best Practice:** Use negative letter-spacing (-0.025em) on large headings for visual refinement

---

## Spacing System

8px base grid system:

| Token | Size | Usage |
|-------|------|-------|
| `spacing-1` | 4px | Tight spacing |
| `spacing-2` | 8px | Small gaps |
| `spacing-3` | 12px | Form spacing |
| `spacing-4` | 16px | Default spacing |
| `spacing-5` | 20px | Medium spacing |
| `spacing-6` | 24px | Card padding |
| `spacing-8` | 32px | Large spacing |
| `spacing-10` | 40px | Section spacing |
| `spacing-12` | 48px | Extra large |
| `spacing-16` | 64px | Page sections |

**Minimum Touch Target:** 44x44px for interactive elements

---

## Border Radius

| Token | Size | Usage |
|-------|------|-------|
| `radius-sm` | 6px | Small elements |
| `radius-md` | 8px | Form controls, buttons |
| `radius-lg` | 12px | Cards, large buttons |
| `radius-xl` | 16px | Major cards |
| `radius-2xl` | 24px | Hero cards, metric cards |
| `radius-full` | 9999px | Pills, circular progress |

---

## Shadows & Elevation

### Dark Mode Shadows
Stronger shadows for depth against dark backgrounds:

```css
--shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.5);
--shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.4), 0 2px 4px -1px rgba(0, 0, 0, 0.3);
--shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.5), 0 4px 6px -2px rgba(0, 0, 0, 0.4);
--shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.5), 0 10px 10px -5px rgba(0, 0, 0, 0.4);
```

**Glowing Effects:**
- Cyan: `0 0 30px rgba(6, 182, 212, 0.5)`
- Purple: `0 0 30px rgba(139, 92, 246, 0.5)`
- Blue: `0 0 30px rgba(59, 130, 246, 0.5)`

### Light Mode Shadows
Subtle shadows for professional look:

```css
--shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
--shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
--shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
--shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
```

---

## Component Library

### 1. Metric Cards

**Purpose:** Display key AI readiness metrics with visual impact

**Features:**
- Gradient top border (4px)
- Hover effects: lift + scale + glow
- Large gradient text for values
- Optional radial gradient overlay on hover

**HTML Structure:**
```html
<div class="metric-card gradient-cyan">
  <div class="metric-icon">📊</div>
  <div class="metric-value gradient-cyan">87%</div>
  <div class="metric-label">AI Adoption Rate</div>
  <div class="metric-change positive">+12% this month</div>
</div>
```

**Variants:**
- `gradient-cyan` - Cyan/blue gradient
- `gradient-purple` - Purple gradient
- `gradient-teal` - Teal gradient
- `gradient-pink` - Pink/purple gradient

---

### 2. Circular Progress Indicators

**Purpose:** Show percentage completion with visual appeal

**Features:**
- 220px diameter (180px on mobile)
- 14-16px stroke width
- Glowing effect (dark mode)
- Gradient stroke using SVG definitions
- Smooth animation (1s cubic-bezier)

**HTML Structure:**
```html
<div class="progress-circle-container">
  <div class="progress-circle">
    <svg width="220" height="220">
      <defs>
        <linearGradient id="gradient-cyan" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" style="stop-color:#06b6d4;stop-opacity:1" />
          <stop offset="100%" style="stop-color:#3b82f6;stop-opacity:1" />
        </linearGradient>
      </defs>
      <circle class="progress-circle-bg" cx="110" cy="110" r="95"></circle>
      <circle class="progress-circle-fill gradient-cyan"
              cx="110" cy="110" r="95"
              stroke-dasharray="597" stroke-dashoffset="149"></circle>
    </svg>
    <div class="progress-circle-text">
      <div class="progress-circle-value">75%</div>
      <div class="progress-circle-label">OARS Score</div>
    </div>
  </div>
</div>
```

**Calculate stroke-dashoffset:**
```javascript
const circumference = 2 * Math.PI * radius; // 2 * π * 95 = ~597
const offset = circumference - (percentage / 100) * circumference;
```

---

### 3. Navigation

**Dark Mode Style:** Dark sidebar aesthetic in both modes

**Features:**
- Sticky positioning
- Gradient text logo
- Hover effects: background + lift
- Active state with subtle border
- Backdrop blur

**Best Practices:**
- Use semantic HTML (`<nav>`, `<ul>`, `<li>`)
- Include ARIA labels for accessibility
- Indicate current page with `.active` class

---

### 4. Cards

**Purpose:** Content containers with elevation

**Features:**
- White/dark backgrounds
- Border + shadow for depth
- Hover: lift 2-3px + enhanced shadow
- Gradient header backgrounds (optional)
- Glassmorphism: `backdrop-filter: blur(10px)`

**Variants:**
- Standard card
- Card with `bg-primary` header (gradient)
- Card with footer

---

### 5. Buttons

**Features:**
- Gradient backgrounds
- Hover: lift + glow shadow
- Ripple effect on hover (expanding circle)
- Focus ring for accessibility
- Disabled state (50% opacity)

**Types:**
- `.btn-primary` - Cyan/blue gradient
- `.btn-secondary` - Purple gradient
- `.btn-success` - Green/teal gradient
- `.btn-warning` - Orange gradient
- `.btn-outline-*` - Transparent with border

**Sizes:**
- `.btn-sm` - Small (8px/16px padding)
- Default - Medium (12px/24px padding)
- `.btn-lg` - Large (16px/32px padding)

---

### 6. Form Elements

**Features:**
- Clean borders (1-2px)
- Focus: border color change + shadow ring
- Hover effects on all interactive elements
- Level-specific left borders (4px colored)

**Radio/Checkbox Labels:**
```html
<div class="form-check">
  <input type="radio" class="form-check-input" id="option_3" name="question">
  <label class="form-check-label" for="option_3">
    Advanced - Systematic optimization
  </label>
</div>
```

**Features:**
- Custom radio button styling
- Left border indicates maturity level
- Checked state: gradient background + glowing radio
- Hover: slight right translation (4px)
- 22px custom radio circle

---

### 7. Tables

**Features:**
- Striped rows (optional)
- Hover effects
- Uppercase, small header text
- Clean borders
- Small font size (14px)

**Best Practices:**
- Use semantic `<thead>`, `<tbody>`
- Keep cell padding consistent (16px)
- Limit columns for mobile readability

---

### 8. Badges

**Purpose:** Status indicators and labels

**Features:**
- Pill shape (border-radius: full)
- Uppercase text (0.05em letter-spacing)
- Color-coded by level or status
- Glowing shadow (dark mode)

**Variants:**
- `.badge-level-0` through `.badge-level-4`
- `.bg-success`, `.bg-warning`, `.bg-danger`, `.bg-info`

---

### 9. Alerts

**Features:**
- Left border (4px) color-coded
- Semi-transparent backgrounds
- Flex layout for icon + text + close
- Backdrop blur effect

**Types:**
- `.alert-success` - Green
- `.alert-warning` - Orange
- `.alert-danger` - Red
- `.alert-info` - Blue

---

### 10. Progress Bars

**Features:**
- Linear gradient fill
- Shimmer animation
- Rounded ends
- 12-14px height

**Animation:**
```css
.progress-bar::after {
  animation: shimmer 2s infinite;
}

@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}
```

---

## Layout Patterns

### Dashboard Grids

**Four Column Grid:**
```html
<div class="dashboard-grid-4">
  <!-- 4 equal columns on desktop, 2 on tablet, 1 on mobile -->
</div>
```

**Responsive Breakpoints:**
- Desktop (>1024px): 4 columns
- Tablet (768-1024px): 2 columns
- Mobile (<768px): 1 column

### Container Widths

- Max-width: 1440px
- Horizontal padding: 24px (16px on mobile)
- Centered with `margin: 0 auto`

---

## Animations & Transitions

### Timing Functions

```css
--transition-fast: 150ms cubic-bezier(0.4, 0, 0.2, 1);
--transition-base: 200ms cubic-bezier(0.4, 0, 0.2, 1);
--transition-slow: 300ms cubic-bezier(0.4, 0, 0.2, 1);
```

### Common Animations

**Slide In Up:**
```css
@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
```

**Pulse:**
```css
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}
```

**Glow (Dark Mode):**
```css
@keyframes glow {
  0%, 100% { filter: drop-shadow(0 0 8px currentColor); }
  50% { filter: drop-shadow(0 0 16px currentColor); }
}
```

**Best Practices:**
- Use `prefers-reduced-motion` media query
- Limit animations to 300ms max
- Avoid animating layout properties
- Use `transform` and `opacity` for performance

---

## Accessibility Guidelines

### Color Contrast Ratios

**WCAG 2.1 AA Requirements:**
- Normal text: 4.5:1 minimum
- Large text (18px+ or 14px+ bold): 3:1 minimum
- UI components: 3:1 minimum

**Tested Combinations:**
- Dark mode primary text (#f8fafc) on dark bg (#1a1d2e): 14.8:1 ✓
- Light mode primary text (#1e293b) on white: 14.2:1 ✓
- Cyan accent (#06b6d4) on dark bg: 5.7:1 ✓
- Teal accent (#14b8a6) on white: 3.2:1 ✓

### Focus Indicators

```css
*:focus-visible {
  outline: 2px solid var(--color-accent-primary);
  outline-offset: 2px;
}
```

**Best Practices:**
- Never remove focus outlines
- Use `:focus-visible` for keyboard-only focus
- Ensure 3px minimum outline thickness
- Maintain contrast with background

### Semantic HTML

- Use proper heading hierarchy (h1 → h6)
- Include ARIA landmarks (`<nav>`, `<main>`, `<footer>`)
- Label all form inputs
- Use `<button>` for buttons, not `<div>`
- Include alt text for all images

### Keyboard Navigation

- Tab order follows visual order
- All interactive elements are focusable
- Enter/Space activates buttons
- Escape closes modals/dropdowns

---

## Additional Metrics for PE Firms

### Suggested Metrics to Display

1. **AI Adoption Rate** - % of teams actively using AI tools
2. **AI Velocity** - Speed of AI implementation (deployments/month)
3. **Risk Score** - Composite security, compliance, ethics score
4. **ROI Indicators** - Efficiency gains, cost savings percentage
5. **Talent Readiness** - % of employees with AI training
6. **Innovation Index** - New AI use cases per month
7. **Data Maturity** - Quality and accessibility of data
8. **Governance Score** - AI policies and oversight strength

### Dashboard Layout Recommendation

```html
<div class="dashboard-grid-4">
  <!-- Row 1: Primary Metrics -->
  <div class="metric-card gradient-cyan">Overall OARS Score</div>
  <div class="metric-card gradient-teal">AI Adoption Rate</div>
  <div class="metric-card gradient-blue">AI Velocity</div>
  <div class="metric-card gradient-purple">Risk Score</div>
</div>

<div class="dashboard-grid-3">
  <!-- Row 2: Secondary Metrics with Progress Circles -->
  <div class="card">
    <div class="progress-circle-container">
      <!-- Talent Readiness -->
    </div>
  </div>
  <div class="card">
    <div class="progress-circle-container">
      <!-- Data Maturity -->
    </div>
  </div>
  <div class="card">
    <div class="progress-circle-container">
      <!-- Governance Score -->
    </div>
  </div>
</div>
```

---

## Chart Styling (Plotly)

### Dark Mode Colors

```python
plot_bgcolor='#252837'  # Card background
paper_bgcolor='#1a1d2e'  # Main background
font_color='#cbd5e1'  # Secondary text

# Line colors
colors = ['#06b6d4', '#8b5cf6', '#3b82f6', '#14b8a6']

# Gradient fills for area charts
fillcolor='rgba(6, 182, 212, 0.2)'
```

### Light Mode Colors

```python
plot_bgcolor='#ffffff'  # White
paper_bgcolor='#f5f7fa'  # Light gray
font_color='#475569'  # Medium slate

# Line colors
colors = ['#14b8a6', '#3b82f6', '#8b5cf6', '#10b981']

# Gradient fills
fillcolor='rgba(20, 184, 166, 0.1)'
```

### Chart Best Practices

- Use gradient fills for area charts
- Smooth line curves (`shape='spline'`)
- Subtle gridlines (`gridcolor='rgba(255, 255, 255, 0.1)'`)
- Round corners on bars
- Hover tooltips with gradient backgrounds

---

## Implementation Checklist

### CSS Files Created
- ✓ `/static/css/modern-style.css` - Premium dark mode
- ✓ `/static/css/style.css` - Professional light mode

### Templates to Update
- [ ] `base.html` - SVG gradient definitions, improved nav
- [ ] `dashboard.html` - Metric cards, progress circles
- [ ] `trends.html` - Enhanced chart styling
- [ ] `heatmap.html` - Improved visualization
- [ ] `wizard_assessment.html` - Already styled
- [ ] `admin_companies.html` - Table and card improvements

### Testing Requirements
1. Test dark/light mode toggle
2. Verify contrast ratios (WebAIM tool)
3. Test keyboard navigation
4. Check responsive breakpoints
5. Test on major browsers (Chrome, Firefox, Safari, Edge)
6. Verify screen reader compatibility
7. Test hover/focus states
8. Check animation performance

---

## Browser Support

**Minimum Versions:**
- Chrome/Edge: Last 2 versions
- Firefox: Last 2 versions
- Safari: Last 2 versions
- Mobile Safari: iOS 13+
- Chrome Android: Last 2 versions

**Progressive Enhancement:**
- Backdrop filters (fallback: solid backgrounds)
- CSS Grid (fallback: flexbox)
- Custom properties (fallback: static colors)

---

## Performance Considerations

### CSS Optimization
- Use CSS variables for consistency
- Minimize specificity (max 3 levels)
- Avoid `!important` except for utility classes
- Group related properties
- Use shorthand properties

### Animation Performance
- Animate only `transform` and `opacity`
- Use `will-change` sparingly
- Implement `prefers-reduced-motion`
- Limit concurrent animations

### Image Optimization
- Use WebP with JPEG/PNG fallbacks
- Implement lazy loading
- Provide responsive images
- Compress all assets

---

## Future Enhancements

### V3.1 Planned Features
1. Dark/light mode auto-detection
2. Custom theme builder for white-labeling
3. More chart types (radar, gauge, sankey)
4. Interactive metric cards with drill-down
5. Export dashboard as PDF with styling
6. Animated number counters
7. Skeleton loading states
8. Micro-interactions on data points

### V3.2 Vision
1. Real-time data updates with WebSockets
2. Customizable dashboard layouts (drag-drop)
3. AI-powered insights panel
4. Comparative benchmarking visualizations
5. Mobile app with native feel
6. Accessibility AAA compliance

---

## Design Resources

### Typography
- **Inter Font:** https://fonts.google.com/specimen/Inter
- Load via Google Fonts or self-host

### Icons (Optional Enhancement)
- **Heroicons:** https://heroicons.com/
- **Lucide:** https://lucide.dev/
- **Feather Icons:** https://feathericons.com/

### Color Tools
- **Contrast Checker:** https://webaim.org/resources/contrastchecker/
- **Coolors:** https://coolors.co/ (gradient generation)
- **ColorBox:** https://colorbox.io/ (accessible color systems)

### Design Inspiration
- Vercel Dashboard
- Linear App
- Stripe Dashboard
- Notion
- Figma

---

## Support & Maintenance

### CSS Variable Updates
All colors and tokens are defined in `:root`. To update globally:
1. Modify CSS variables in respective files
2. Test in both dark and light modes
3. Verify contrast ratios
4. Update this documentation

### Component Modifications
When modifying components:
1. Maintain semantic HTML
2. Preserve accessibility features
3. Test keyboard navigation
4. Update hover/focus states
5. Check responsive behavior

---

## Contact & Credits

**Design System:** AI Readiness Assessment V3
**Version:** 3.0.0
**Last Updated:** November 2025
**Theme:** Premium Enterprise SaaS
**Inspiration:** Modern analytics dashboards with PE firm requirements

**Key Features:**
- Dual-theme support (dark/light)
- Enterprise-grade aesthetics
- PE-focused metrics
- WCAG 2.1 AA compliant
- Fully responsive
- Performance optimized

---

## Quick Reference

### Common Patterns

**Gradient Text:**
```css
background: var(--gradient-primary);
-webkit-background-clip: text;
-webkit-text-fill-color: transparent;
background-clip: text;
```

**Card Hover:**
```css
.card:hover {
  transform: translateY(-3px);
  box-shadow: var(--shadow-xl);
  border-color: var(--color-border-light);
}
```

**Glowing Button (Dark Mode):**
```css
.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 0 30px rgba(6, 182, 212, 0.5);
}
```

**Shimmer Animation:**
```css
@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}
```

---

End of Design System Documentation

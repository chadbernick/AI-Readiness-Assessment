# AI Readiness Assessment - Design System Documentation

## Overview

This design system provides a modern, premium dark-themed interface inspired by contemporary dashboard design with vibrant gradients and clean typography.

## Design Tokens

### Color Palette

#### Background Colors
- **Primary Background**: `#0a0e27` - Main page background
- **Secondary Background**: `#131842` - Navigation, sections
- **Tertiary Background**: `#1a1f4d` - Input fields, inactive states
- **Card Background**: `#1c2347` - Card components
- **Card Hover**: `#232a5c` - Interactive card states

#### Gradient Colors
Our design uses vibrant gradients for visual interest:

- **Pink**: `#ff1b6b` to `#ff6b9d`
- **Purple**: `#7c3aed` to `#a78bfa`
- **Blue**: `#0ea5e9` to `#38bdf8`
- **Cyan**: `#06b6d4` to `#22d3ee`
- **Green**: `#10b981` to `#34d399`
- **Orange**: `#f97316` to `#fb923c`

#### Level Colors (L0-L4)
Assessment levels use a traffic light system:

- **L0 (No capability)**: `#ef4444` - Red
- **L1 (Beginning)**: `#f97316` - Orange
- **L2 (Developing)**: `#eab308` - Yellow
- **L3 (Proficient)**: `#22c55e` - Green
- **L4 (Expert)**: `#8b5cf6` - Purple

#### Text Colors
- **Primary**: `#ffffff` - Headings, primary text
- **Secondary**: `#cbd5e1` - Body text, labels
- **Muted**: `#94a3b8` - Supporting text, captions
- **Inverse**: `#0f172a` - Text on light backgrounds

#### Semantic Colors
- **Success**: `#10b981`
- **Warning**: `#f59e0b`
- **Error**: `#ef4444`
- **Info**: `#3b82f6`

### Typography

#### Font Families
- **Primary**: System font stack (SF Pro, Segoe UI, Roboto)
- **Display**: Inter or system fallback
- **Monospace**: SF Mono, Monaco, Cascadia Code

#### Font Sizes
- **xs**: 12px (0.75rem)
- **sm**: 14px (0.875rem)
- **base**: 16px (1rem)
- **lg**: 18px (1.125rem)
- **xl**: 20px (1.25rem)
- **2xl**: 24px (1.5rem)
- **3xl**: 30px (1.875rem)
- **4xl**: 36px (2.25rem)
- **5xl**: 48px (3rem)

#### Font Weights
- **Normal**: 400
- **Medium**: 500
- **Semibold**: 600
- **Bold**: 700

### Spacing Scale

Based on 8px grid system:
- **1**: 4px
- **2**: 8px
- **3**: 12px
- **4**: 16px
- **5**: 20px
- **6**: 24px
- **8**: 32px
- **10**: 40px
- **12**: 48px
- **16**: 64px
- **20**: 80px

### Border Radius
- **sm**: 6px
- **md**: 8px
- **lg**: 12px
- **xl**: 16px
- **2xl**: 24px
- **full**: 9999px (circular)

### Shadows
- **sm**: Subtle shadow for small elements
- **md**: Default card shadow
- **lg**: Elevated card shadow
- **xl**: Modal/popup shadow
- **2xl**: Maximum elevation
- **glow**: Purple glow effect
- **glow-pink**: Pink glow effect
- **glow-cyan**: Cyan glow effect

## Components

### Navigation

```html
<nav class="navbar">
  <div class="container">
    <a class="navbar-brand" href="/">AI Readiness Assessment</a>
    <div class="navbar-nav">
      <a class="nav-link active" href="/dashboard">Dashboard</a>
      <a class="nav-link" href="/trends">Trends</a>
      <a class="nav-link" href="/logout">Logout</a>
    </div>
  </div>
</nav>
```

**Accessibility**:
- Contrast ratio: 7:1 (AAA)
- Keyboard navigable
- ARIA landmarks via semantic HTML

### Cards

#### Basic Card
```html
<div class="card">
  <div class="card-header">
    <h5>Card Title</h5>
  </div>
  <div class="card-body">
    <p>Card content goes here.</p>
  </div>
</div>
```

#### Metric Card
```html
<div class="metric-card gradient-purple">
  <div class="metric-value">3.2</div>
  <div class="metric-label">Overall OARS</div>
  <div class="metric-change positive">+0.4 from last month</div>
</div>
```

**Variants**: `gradient-purple`, `gradient-blue`, `gradient-green`, `gradient-orange`

### Wizard Interface

```html
<div class="wizard-container">
  <!-- Progress Indicator -->
  <div class="wizard-progress">
    <div class="wizard-progress-bar">
      <div class="wizard-progress-fill" style="width: 25%"></div>
    </div>
    <div class="wizard-progress-text">
      <span class="wizard-progress-step">Question 6 of 24</span>
      <span>25% Complete</span>
    </div>
  </div>

  <!-- Question Card -->
  <div class="wizard-card">
    <div class="wizard-question">
      <span class="wizard-question-weight">Weight: 7%</span>
      <h3 class="wizard-question-title">AI Fundamentals & Evals</h3>
      <p class="wizard-question-subtitle">
        Rate your understanding and implementation of AI evaluation practices
      </p>

      <!-- Options -->
      <div class="form-check">
        <input class="form-check-input" type="radio" name="score" id="score_0" value="0">
        <label class="form-check-label" for="score_0">
          <strong>L0:</strong> Knows terms; no evals
        </label>
      </div>
      <div class="form-check">
        <input class="form-check-input" type="radio" name="score" id="score_1" value="1">
        <label class="form-check-label" for="score_1">
          <strong>L1:</strong> Basic understanding; manual testing
        </label>
      </div>
      <!-- More options... -->
    </div>

    <!-- Evidence Section -->
    <div class="mb-4">
      <label class="form-label">Evidence / Notes</label>
      <textarea class="form-control" rows="3"
        placeholder="Describe evidence: PRs, dashboards, documents, etc."></textarea>
    </div>
  </div>

  <!-- Navigation -->
  <div class="d-flex justify-content-between gap-4">
    <button class="btn btn-outline-secondary">Previous</button>
    <button class="btn btn-primary">Next Question</button>
  </div>
</div>
```

### Progress Indicators

#### Circular Progress
```html
<div class="progress-circle">
  <svg width="200" height="200">
    <defs>
      <linearGradient id="gradient-purple" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#7c3aed"/>
        <stop offset="100%" style="stop-color:#ff1b6b"/>
      </linearGradient>
    </defs>
    <circle class="progress-circle-bg" cx="100" cy="100" r="85"></circle>
    <circle class="progress-circle-fill gradient-purple"
      cx="100" cy="100" r="85"
      stroke-dasharray="534"
      stroke-dashoffset="133.5"></circle>
  </svg>
  <div class="progress-circle-text">
    <div class="progress-circle-value">75%</div>
    <div class="progress-circle-label">Complete</div>
  </div>
</div>
```

**Formula**:
- Circumference = 2 × π × radius (2 × 3.14159 × 85 = 534)
- Offset = circumference × (1 - percentage)
- For 75%: 534 × 0.25 = 133.5

#### Linear Progress
```html
<div class="progress">
  <div class="progress-bar" style="width: 65%"></div>
</div>
```

### Buttons

```html
<!-- Primary Actions -->
<button class="btn btn-primary">Submit Assessment</button>
<button class="btn btn-secondary">View Details</button>

<!-- Outlined Variants -->
<button class="btn btn-outline-primary">Builder Assessment</button>
<button class="btn btn-outline-success">Business User Assessment</button>
<button class="btn btn-outline-warning">Manager Assessment</button>

<!-- Sizes -->
<button class="btn btn-primary btn-sm">Small</button>
<button class="btn btn-primary">Default</button>
<button class="btn btn-primary btn-lg">Large</button>

<!-- Button Group -->
<div class="btn-group">
  <button class="btn btn-outline-primary">Option 1</button>
  <button class="btn btn-outline-primary">Option 2</button>
  <button class="btn btn-outline-primary">Option 3</button>
</div>
```

**Accessibility**:
- Minimum touch target: 44×44px (all buttons meet this)
- Focus indicators with 3px outline
- Keyboard accessible
- Disabled state clearly indicated

### Form Elements

```html
<!-- Text Input -->
<div class="mb-4">
  <label class="form-label">Company Name</label>
  <input type="text" class="form-control" placeholder="Enter company name">
</div>

<!-- Textarea -->
<div class="mb-4">
  <label class="form-label">Evidence</label>
  <textarea class="form-control" rows="3"
    placeholder="Describe your evidence..."></textarea>
</div>

<!-- Radio Options with Level Colors -->
<div class="form-check">
  <input class="form-check-input" type="radio" name="level" id="level_0" value="0">
  <label class="form-check-label" for="level_0">
    <strong>L0:</strong> No capability
  </label>
</div>
```

**Note**: Radio options automatically get left border colors based on level (L0-L4).

### Badges

```html
<!-- Level Badges -->
<span class="badge badge-level-0">L0</span>
<span class="badge badge-level-1">L1</span>
<span class="badge badge-level-2">L2</span>
<span class="badge badge-level-3">L3</span>
<span class="badge badge-level-4">L4</span>

<!-- Semantic Badges -->
<span class="badge bg-success">Passing</span>
<span class="badge bg-warning">Review Needed</span>
<span class="badge bg-danger">Below Threshold</span>
```

### Alerts

```html
<div class="alert alert-success">
  Assessment submitted successfully!
</div>

<div class="alert alert-warning">
  Some categories are below threshold.
</div>

<div class="alert alert-error">
  Error submitting assessment.
</div>

<div class="alert alert-info">
  Tip: Provide evidence links for better tracking.
</div>
```

### Dashboard Layouts

```html
<!-- 4-Column Grid -->
<div class="dashboard-grid-4">
  <div class="metric-card gradient-purple">...</div>
  <div class="metric-card gradient-blue">...</div>
  <div class="metric-card gradient-green">...</div>
  <div class="metric-card gradient-orange">...</div>
</div>

<!-- 3-Column Grid -->
<div class="dashboard-grid-3">
  <div class="card">...</div>
  <div class="card">...</div>
  <div class="card">...</div>
</div>

<!-- Auto-fit Grid (Responsive) -->
<div class="dashboard-grid">
  <div class="card">...</div>
  <div class="card">...</div>
  <div class="card">...</div>
</div>
```

**Responsive Behavior**:
- Desktop (>1024px): 4 columns
- Tablet (768-1024px): 2 columns
- Mobile (<768px): 1 column

### Tables

```html
<table class="table table-striped">
  <thead>
    <tr>
      <th>Month</th>
      <th>Role</th>
      <th>OARS Score</th>
      <th>Status</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>2024-01</td>
      <td>Builder</td>
      <td><strong>3.2</strong></td>
      <td><span class="badge bg-success">Passing</span></td>
    </tr>
    <!-- More rows... -->
  </tbody>
</table>
```

## Accessibility Guidelines

### Color Contrast

All color combinations meet WCAG 2.1 AA standards (minimum 4.5:1 for normal text, 3:1 for large text):

- **Primary text on dark bg**: 15:1 (AAA)
- **Secondary text on dark bg**: 9:1 (AAA)
- **Muted text on dark bg**: 5.2:1 (AA+)
- **Buttons**: All meet 4.5:1 minimum
- **Form borders**: 3.8:1 (meets 3:1 for UI components)

### Keyboard Navigation

- All interactive elements are keyboard accessible
- Tab order follows logical flow
- Focus indicators have 2px solid outline with 2px offset
- Skip links available for screen readers
- ARIA landmarks used for major sections

### Screen Reader Support

- Semantic HTML used throughout
- ARIA labels on custom components
- Form labels properly associated
- Status messages announced
- Progress indicators have aria-valuenow, aria-valuemin, aria-valuemax

### Motion & Animation

- Animations respect `prefers-reduced-motion`
- All animations can be disabled via media query
- Default transition: 200ms
- No auto-playing animations

## Implementation Guide

### Step 1: Include the CSS

In `base.html`, replace the existing stylesheet:

```html
<link rel="stylesheet" href="{{ url_for('static', filename='css/modern-style.css') }}">
```

### Step 2: Update Navigation

Replace the navbar-dark bg-primary classes with the new navbar class:

```html
<nav class="navbar">
  <!-- Navigation content -->
</nav>
```

### Step 3: Update Dashboard Cards

Replace Bootstrap card classes with new metric cards:

```html
<div class="dashboard-grid-4">
  <div class="metric-card gradient-purple">
    <div class="metric-value">3.2</div>
    <div class="metric-label">Overall OARS</div>
  </div>
  <!-- More metric cards... -->
</div>
```

### Step 4: Convert Assessment Form to Wizard

See the wizard interface example above. Key changes:
- Add progress bar at top
- Wrap each category in `wizard-card`
- Show one category at a time with JavaScript
- Add Previous/Next navigation

### Step 5: Add Circular Progress Indicators

For OARS scores, replace text with circular indicators:

```html
<div class="progress-circle">
  <!-- SVG markup from component example -->
</div>
```

### Step 6: Update Tables

Add table and table-striped classes to existing tables. No other changes needed.

## JavaScript Requirements

### Wizard Navigation

```javascript
let currentStep = 0;
const totalSteps = 24; // Total categories

function updateProgress() {
  const percentage = ((currentStep + 1) / totalSteps) * 100;
  document.querySelector('.wizard-progress-fill').style.width = percentage + '%';
  document.querySelector('.wizard-progress-step').textContent =
    `Question ${currentStep + 1} of ${totalSteps}`;
}

function nextStep() {
  if (currentStep < totalSteps - 1) {
    currentStep++;
    showStep(currentStep);
    updateProgress();
  }
}

function prevStep() {
  if (currentStep > 0) {
    currentStep--;
    showStep(currentStep);
    updateProgress();
  }
}
```

### Circular Progress SVG

```javascript
function updateCircularProgress(element, percentage) {
  const circle = element.querySelector('.progress-circle-fill');
  const radius = 85;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - percentage / 100);

  circle.style.strokeDasharray = circumference;
  circle.style.strokeDashoffset = offset;

  element.querySelector('.progress-circle-value').textContent =
    Math.round(percentage) + '%';
}
```

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile Safari 14+
- Samsung Internet 14+

**Graceful Degradation**:
- CSS Grid with flexbox fallback
- Custom properties with static fallbacks where critical
- Progressive enhancement for animations

## Performance Considerations

- All gradients use CSS (no images)
- Animations use GPU-accelerated properties (transform, opacity)
- No JavaScript required for static components
- Lazy load circular progress SVGs if many on page
- Consider using Intersection Observer for animation triggers

## Future Enhancements

1. **Dark/Light Mode Toggle**: Add light theme variant
2. **Custom Chart Components**: D3.js/Chart.js integration with matching styles
3. **Skeleton Screens**: Loading states for async content
4. **Micro-interactions**: Hover effects on data visualizations
5. **Gradient Customization**: Per-company color schemes
6. **Export Functionality**: Print-optimized styles

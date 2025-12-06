# Component Showcase - Visual Reference

## Color Palette Reference

### Level Colors (L0-L4)

Visual representation of assessment levels:

```
L0: ████ #ef4444 (Red)      - No capability / Not started
L1: ████ #f97316 (Orange)   - Beginning / Basic awareness
L2: ████ #eab308 (Yellow)   - Developing / Intermediate
L3: ████ #22c55e (Green)    - Proficient / Advanced
L4: ████ #8b5cf6 (Purple)   - Expert / Mastery
```

### Gradient Combinations

Primary gradients used throughout the design:

```
Purple-Pink:  #7c3aed → #ff1b6b  (Primary actions, OARS scores)
Blue-Cyan:    #0ea5e9 → #06b6d4  (Builder metrics)
Green-Teal:   #10b981 → #06b6d4  (Business User metrics)
Orange-Pink:  #f97316 → #ff1b6b  (Manager metrics)
```

### Background Hierarchy

```
Primary:   #0a0e27  (Darkest - Page background)
Secondary: #131842  (Dark - Navigation, sections)
Tertiary:  #1a1f4d  (Medium - Input fields)
Card:      #1c2347  (Medium - Card backgrounds)
Elevated:  #232a5c  (Lightest - Hover states)
```

## Typography Scale

### Headings

```
H1: 36px (2.25rem) Bold    - Page titles
H2: 30px (1.875rem) Bold   - Section headers
H3: 24px (1.5rem) Bold     - Card titles, wizard questions
H4: 20px (1.25rem) Bold    - Subsections
H5: 18px (1.125rem) Bold   - Card headers
H6: 16px (1rem) Bold       - Small headers
```

### Body Text

```
Large:   18px (1.125rem)   - Emphasis text
Base:    16px (1rem)       - Standard body text
Small:   14px (0.875rem)   - Secondary text, labels
XSmall:  12px (0.75rem)    - Captions, badges
```

### Metric Display

```
Hero:    48px (3rem)       - Large metric values
Display: 36px (2.25rem)    - Circular progress values
```

## Spacing Examples

Using 8px base grid:

```
Tight:     4px  (var(--spacing-1))   - Icon gaps
Close:     8px  (var(--spacing-2))   - Button groups
Compact:   12px (var(--spacing-3))   - Form elements
Default:   16px (var(--spacing-4))   - Standard spacing
Relaxed:   24px (var(--spacing-6))   - Card padding
Spacious:  32px (var(--spacing-8))   - Section spacing
Generous:  48px (var(--spacing-12))  - Major sections
```

## Component States

### Button States

```
Default:   Normal appearance with gradient
Hover:     Lift effect (translateY(-2px)) + glow shadow
Active:    Return to normal position
Focus:     3px purple outline, 2px offset
Disabled:  50% opacity, no pointer events
```

### Form Input States

```
Default:   Tertiary background, border visible
Focus:     Card background, purple border, purple glow
Error:     Red border, red glow
Disabled:  Lower opacity, no interaction
```

### Card States

```
Default:   Elevated with shadow
Hover:     Slight lift (translateY(-2px)), enhanced shadow
Active:    Normal position
```

### Radio Option States

```
Default:   Tertiary background, subtle border
Hover:     Slide right (translateX(4px)), lighter background
Selected:  Gradient background, purple border, purple glow
Focus:     Purple outline for keyboard nav
```

## Layout Patterns

### Dashboard Header

```
┌─────────────────────────────────────────┐
│ AI Readiness Assessment  (gradient text)│
│ Domain: Technology                       │
└─────────────────────────────────────────┘
```

### Metric Card Grid (4 columns)

```
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
│   3.2    │ │   2.8    │ │   3.4    │ │   2.9    │
│ Overall  │ │ Builder  │ │ Business │ │ Manager  │
│ +0.4 ↑   │ │          │ │          │ │          │
└──────────┘ └──────────┘ └──────────┘ └──────────┘
```

### Wizard Progress Bar

```
┌─────────────────────────────────────────┐
│ ████████████░░░░░░░░░░░░░░░░░░░░░ 40%  │
│ Question 10 of 24           40% Complete│
└─────────────────────────────────────────┘
```

### Question Card Layout

```
┌─────────────────────────────────────────┐
│ Weight: 7%                              │
│                                         │
│ AI Fundamentals & Evals         (H3)   │
│ Rate your capability...         (muted)│
│                                         │
│ ┌─────────────────────────────────────┐│
│ │ ○ L0: No capability             (red││
│ └─────────────────────────────────────┘│
│ ┌─────────────────────────────────────┐│
│ │ ○ L1: Basic understanding   (orange││
│ └─────────────────────────────────────┘│
│ ┌─────────────────────────────────────┐│
│ │ ● L2: Building test sets    (yellow││
│ └─────────────────────────────────────┘│
│                                         │
│ Evidence / Notes                        │
│ ┌─────────────────────────────────────┐│
│ │ [text area]                          ││
│ └─────────────────────────────────────┘│
└─────────────────────────────────────────┘
```

### Circular Progress Indicator

```
        ┌────────┐
      ╱          ╲
     │     3.2    │  ← Gradient stroke
     │    Score   │  ← Label
      ╲          ╱
        └────────┘
     [Passing]  ← Badge
```

### Table Layout

```
┌─────────┬──────────┬───────┬──────────┐
│ MONTH   │ ROLE     │ OARS  │ STATUS   │
├─────────┼──────────┼───────┼──────────┤
│ 2024-01 │ Builder  │ 3.2   │ Passing  │
│ 2024-02 │ Business │ 2.9   │ Review   │
│ 2024-03 │ Manager  │ 3.0   │ Passing  │
└─────────┴──────────┴───────┴──────────┘
```

## Animation Timing

### Transitions

```
Fast:    150ms  - Hover effects, small changes
Base:    200ms  - Default transitions
Slow:    300ms  - Page transitions, larger movements
Wizard:  1000ms - Circular progress fill animation
```

### Easing Functions

```
Default:     cubic-bezier(0.4, 0, 0.2, 1)  - All transitions
Ease-out:    Used for animations entering viewport
Ease-in-out: Used for reversible animations
```

## Icon Usage Recommendations

While the current design doesn't include icons, here are recommendations:

### Suggested Icon Library
- **Heroicons** - Matches modern aesthetic
- **Lucide** - Clean, minimal
- **Phosphor** - Versatile weight options

### Icon Sizes

```
Small:   16px  - Inline with text
Medium:  20px  - Buttons, labels
Large:   24px  - Headers, prominent actions
XLarge:  32px  - Feature highlights
```

### Icon Colors

```
Primary:    #ffffff  - Navigation, prominent actions
Secondary:  #cbd5e1  - Standard UI icons
Muted:      #94a3b8  - Supporting icons
Accent:     Use gradient colors for featured icons
```

## Shadow Usage Guide

### Shadow Depth Scale

```
None:     No shadow                 - Flat elements
Subtle:   var(--shadow-sm)          - Small elements
Default:  var(--shadow-md)          - Standard cards
Elevated: var(--shadow-lg)          - Important cards
Floating: var(--shadow-xl)          - Modals, popovers
Maximum:  var(--shadow-2xl)         - Hero sections
```

### Special Shadows

```
Glow Purple: var(--shadow-glow)       - Selected states, focus
Glow Pink:   var(--shadow-glow-pink)  - Primary button hover
Glow Cyan:   var(--shadow-glow-cyan)  - Secondary button hover
```

## Border Radius Guide

### Component Rounding

```
Subtle:   6px   (var(--radius-sm))   - Small elements
Default:  8px   (var(--radius-md))   - Inputs, small cards
Large:    12px  (var(--radius-lg))   - Buttons, radio options
XLarge:   16px  (var(--radius-xl))   - Cards, major components
2XLarge:  24px  (var(--radius-2xl))  - Hero sections
Circular: 9999px (var(--radius-full)) - Badges, pills, avatar
```

## Responsive Breakpoints

### Layout Changes

```
Desktop (>1024px):
  - 4-column metric grid
  - 3-column content grid
  - Full navigation visible
  - 200px circular progress

Tablet (768-1024px):
  - 2-column metric grid
  - 2-column content grid
  - Collapsible navigation
  - 180px circular progress

Mobile (<768px):
  - 1-column all grids
  - Stacked navigation
  - 150px circular progress
  - Reduced padding
```

### Typography Scaling

```
Mobile Adjustments:
  H1: 30px (from 36px)
  H2: 24px (from 30px)
  H3: 20px (from 24px)
  Metric: 36px (from 48px)
```

## Accessibility Features

### Focus Indicators

```
All interactive elements:
  - 2px solid purple outline
  - 2px offset from element
  - Visible on keyboard navigation only (:focus-visible)
  - Never hidden
```

### Color Contrast Ratios

```
Primary text:    15:1 (AAA) ✓
Secondary text:   9:1 (AAA) ✓
Muted text:      5.2:1 (AA) ✓
Buttons:         >4.5:1 (AA) ✓
Form borders:    >3:1 (AA) ✓
Level L0 (red):  4.5:1 (AA) ✓
Level L1 (orange): 4.5:1 (AA) ✓
Level L2 (yellow): 8:1 (AAA) ✓
Level L3 (green): 4.5:1 (AA) ✓
Level L4 (purple): 4.5:1 (AA) ✓
```

### ARIA Labels

```
Progress bars:
  role="progressbar"
  aria-valuenow="40"
  aria-valuemin="0"
  aria-valuemax="100"
  aria-label="Assessment progress"

Navigation:
  role="navigation"
  aria-label="Main navigation"

Regions:
  role="region"
  aria-labelledby="section-heading"
```

## Print Styles

When printing, the design automatically:

```
✓ Switches to white background
✓ Uses black text
✓ Hides navigation
✓ Hides buttons
✓ Removes shadows
✓ Adds page break hints
✓ Maintains table borders
✓ Preserves data integrity
```

## Dark Theme Details

The design is dark-first with these principles:

```
1. Background Gradients: Subtle radial gradients add depth
2. Border Contrast: Always lighter than backgrounds
3. Text Hierarchy: White → Light Gray → Muted Gray
4. Glow Effects: Used sparingly for accent
5. Gradients: Vibrant colors on dark backgrounds pop
```

## Best Practices Summary

### DO:
- Use gradients for emphasis and visual interest
- Maintain consistent spacing (8px grid)
- Layer shadows for depth perception
- Use circular progress for key metrics
- Animate transitions smoothly
- Keep text contrast above 4.5:1
- Test keyboard navigation
- Provide clear focus indicators

### DON'T:
- Overuse gradients (2-3 per view max)
- Mix spacing scales randomly
- Stack too many shadows
- Use red/green only for status (add labels)
- Disable animations globally
- Hide focus indicators
- Use placeholder as labels
- Remove required labels

## Code Snippets for Common Tasks

### Creating a New Metric Card

```html
<div class="metric-card gradient-purple">
  <div class="metric-value">{{ value }}</div>
  <div class="metric-label">{{ label }}</div>
  {% if change %}
  <div class="metric-change {{ 'positive' if change > 0 else 'negative' }}">
    {{ "+" if change > 0 else "" }}{{ change }}
  </div>
  {% endif %}
</div>
```

### Adding a Circular Progress

```html
<div class="progress-circle">
  <svg width="200" height="200">
    <circle class="progress-circle-bg" cx="100" cy="100" r="85"></circle>
    <circle class="progress-circle-fill gradient-purple"
      cx="100" cy="100" r="85"
      stroke-dasharray="534"
      stroke-dashoffset="{{ 534 * (1 - (value / max_value)) }}"
      stroke="url(#gradient-purple)"></circle>
  </svg>
  <div class="progress-circle-text">
    <div class="progress-circle-value">{{ value }}</div>
    <div class="progress-circle-label">{{ label }}</div>
  </div>
</div>
```

### Creating a Level Badge

```html
<span class="badge badge-level-{{ level }}">L{{ level }}</span>
```

### Building a Button Group

```html
<div class="btn-group">
  <button class="btn btn-outline-primary">Option 1</button>
  <button class="btn btn-outline-primary">Option 2</button>
  <button class="btn btn-outline-primary">Option 3</button>
</div>
```

## Performance Metrics

Target performance for production:

```
Lighthouse Scores:
  Performance:    >90
  Accessibility:  100
  Best Practices: >90
  SEO:           >90

Core Web Vitals:
  LCP (Largest Contentful Paint):    <2.5s
  FID (First Input Delay):            <100ms
  CLS (Cumulative Layout Shift):      <0.1

Load Metrics:
  First Contentful Paint:  <1.5s
  Time to Interactive:     <3.5s
  Total Blocking Time:     <200ms
```

## Browser-Specific Notes

### Safari
- backdrop-filter may have performance impact
- -webkit- prefixes included for gradients
- Works perfectly on iOS Safari 14+

### Firefox
- All features fully supported
- Excellent performance
- No known issues

### Chrome/Edge
- Best performance
- Full feature support
- Reference browser for testing

### Internet Explorer
- Not supported (uses modern CSS features)
- Consider adding polyfills if IE11 support needed

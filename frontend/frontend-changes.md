# Frontend Changes - Theme Toggle Feature

## Overview
Implemented a theme toggle button allowing users to switch between dark (default) and light modes using CSS custom properties and `data-theme` attribute.

## Files Modified

### 1. index.html
- Added theme toggle button in the header area (top-right corner)
- Uses sun/moon SVG icons for visual indication
- Button includes `aria-label` for accessibility

### 2. style.css
- **CSS Custom Properties (CSS Variables)**:
  - All colors defined as CSS variables on `:root` (dark theme default)
  - Light theme overrides using `body[data-theme="light"]` selector
- **Smooth Transitions**:
  - Added `transition: background-color 0.3s ease, color 0.3s ease` to body
  - Theme toggle button has hover transitions (0.3s ease)
  - Icon rotation animation (0.3s) when switching themes
- **Data-theme attribute**: CSS selectors use `body[data-theme="light"]` instead of class
- Made header visible with flex layout
- Icon visibility controlled via CSS:
  - `.sun-icon` visible in dark mode (default)
  - `.moon-icon` visible in light mode

### 3. script.js
- `initTheme()` function:
  - Reads saved theme from localStorage
  - Uses `data-theme` attribute on body (not class)
  - Click handler toggles theme by setting/removing attribute
  - Persists preference to localStorage

## Implementation Details

### Theme Toggle Mechanism
```javascript
// Toggle theme
themeToggle.addEventListener('click', () => {
    const isLight = document.body.getAttribute('data-theme') === 'light';
    if (isLight) {
        document.body.removeAttribute('data-theme');
        localStorage.setItem('theme', 'dark');
    } else {
        document.body.setAttribute('data-theme', 'light');
        localStorage.setItem('theme', 'light');
    }
});
```

### CSS Variable Structure
- `:root` - dark theme defaults
- `body[data-theme="light"]` - light theme overrides

### Visual Hierarchy
- Primary color maintained (blue) in both themes
- Consistent border and surface styling adjusted for light mode
- Shadows softened in light theme for better aesthetics

## Accessibility Features
- High contrast text (WCAG AA compliant)
- Clear focus indicators with `focus-ring` variable
- Keyboard navigation support
- aria-label on toggle button
- Color choices maintain 4.5:1 contrast ratio

## Color Palette

### Dark Theme (Default)
| Element | Color |
|---------|-------|
| Background | `#0f172a` |
| Surface | `#1e293b` |
| Text Primary | `#f1f5f9` |
| Text Secondary | `#94a3b8` |
| Border | `#334155` |
| Primary | `#3b82f6` |

### Light Theme
| Element | Color |
|---------|-------|
| Background | `#f8fafc` |
| Surface | `#ffffff` |
| Text Primary | `#1e293b` |
| Text Secondary | `#64748b` |
| Border | `#e2e8f0` |
| Primary | `#2563eb` |

## Usage
Click the toggle button in the top-right corner to switch themes. The preference is automatically saved to localStorage.
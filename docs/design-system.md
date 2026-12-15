# Design System

## Overview

The indecisive. design system provides a consistent visual identity across the application. It defines shared colours, typography, spacing, border radii and interactive element styles.

Global styles are maintained in `index.css`. Developers should reuse these styles and CSS variables wherever possible rather than introduce hardcoded values.

## Colour Palette

The colour palette uses warm, natural tones to create a welcoming and approachable experience.

| Variable              | Value     | Intended use                        |
|-----------------------|-----------|-------------------------------------|
| `--color-primary`     | `#243d32` | Primary actions and brand identity  |
| `--color-accent`      | `#c45d3e` | Highlights and visual emphasis      |
| `--color-background`  | `#f5f2eb` | Page backgrounds                    |
| `--color-surface`     | `#fffefa` | Cards, inputs and containers        |
| `--color-secondary`   | `#dce5d8` | Secondary surfaces and hover states |
| `--color-border`      | `#d8d8cd` | Decorative borders and dividers     |
| `--color-input-border`| `#85897e` | Interactive input boundaries        |
| `--color-text`        | `#242622` | Primary text                        |
| `--color-text-muted`  | `#62685e` | Supporting text and descriptions    |

Always reference the appropriate CSS variable rather than its hex value.

```css
.card {
  background-color: var(--color-surface);
  color: var(--color-text);
}
```

## Typography

The application uses two font families:

- **Manrope:** Headings.
- **Inter:** Body text and interactive elements.

| Element | Font size                        | Weight |
|---------|----------------------------------|--------|
| `h1`    | 32–56px (responsive)             | 500    |
| `h2`    | 24px                             | 500    |
| `h3`    | 18px                             | 500    |
| Body    | Browser default (typically 16px) | Normal |

Heading styles are applied globally. Use semantic heading elements wherever possible rather than manually styling text to resemble a heading.

## Spacing

Use the predefined spacing variables to maintain consistent layouts.

| Variable      | Value | Suggested use             |
|---------------|-------|---------------------------|
| `--space-xs`  | 4px   | Small internal gaps       |
| `--space-sm`  | 8px   | Closely related elements  |
| `--space-md`  | 16px  | Standard padding and gaps |
| `--space-lg`  | 24px  | Component spacing         |
| `--space-xl`  | 32px  | Section spacing           |
| `--space-2xl` | 48px  | Large layout spacing      |

Example:

```css
.card {
  padding: var(--space-md);
  margin-bottom: var(--space-lg);
}
```

## Border Radius

| Variable      | Value | Suggested use               |
|---------------|-------|-----------------------------|
| `--radius-sm` | 4px   | Small elements and labels   |
| `--radius-md` | 8px   | Buttons and inputs          |
| `--radius-lg` | 12px  | Cards and larger containers |

## Buttons

Two button variants are available globally. Both inherit shared typography, padding, border radius, transitions and interaction states.

### Primary Button

Use for the main action within a page or component.

```tsx
<button className="button-primary">
  Find a meal
</button>
```

### Secondary Button

Use for supporting actions, such as navigating backwards or cancelling an operation.

```tsx
<button className="button-secondary">
  Go back
</button>
```

Developers should explicitly select a button variant. Buttons without a variant class will not receive the complete visual styling.

### Disabled Buttons

Disabled styling is applied automatically through the HTML `disabled` attribute.

```tsx
<button className="button-primary" disabled>
  Continue
</button>
```

Avoid overriding global hover, focus or disabled states without a specific requirement.

## Form Elements

Inputs, text areas and select elements inherit global styling. Additional classes are not required for their default appearance.

```tsx
<label htmlFor="email">Email address</label>

<input
  id="email"
  name="email"
  type="email"
  placeholder="Enter your email address"
/>
```

Always provide an accessible label for form elements. Placeholder text should not be used as a replacement for a label.

## Component Styling

Component-specific styles should be maintained within their respective component stylesheets.

Global styles should define shared visual foundations, whilst component stylesheets should handle individual layouts and component-specific requirements.

Example:

```css
.meal-card {
  display: flex;
  flex-direction: column;
  gap: var(--space-md);
  padding: var(--space-lg);
  background-color: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
}
```

Avoid redefining existing global styles unnecessarily.

## Accessibility

Accessibility should be considered when creating or modifying components.

- Maintain a minimum contrast ratio of 4.5:1 for normal text and 3:1 for large text.
- Maintain a minimum contrast ratio of 3:1 for visual boundaries required to identify interactive elements.
- Preserve visible keyboard focus indicators.
- Use semantic HTML elements.
- Do not rely solely on colour to communicate information.
- Ensure components remain usable across different screen sizes.
- Test interactive elements using keyboard navigation.

The input border colour is intentionally darker than the decorative border colour to improve the visibility of form elements.

Colour contrast can be verified using the [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/).

## Responsive Design

Components should support both desktop and mobile layouts.

The global stylesheet provides responsive sizing for the primary heading. Individual components remain responsible for their own responsive layouts.

Prefer flexible layouts using Flexbox and CSS Grid rather than fixed dimensions where appropriate.

## Extending the Design System

The design system is intended to evolve alongside the application.

Before introducing a new colour, spacing value or shared style:

1. Check whether an existing variable meets the requirement.
2. Consider whether the requirement is component-specific or application-wide.
3. Discuss significant changes with the team.
4. Update the global stylesheet and this documentation where appropriate.

Avoid introducing new global styles for requirements that only apply to a single component.

## Developer Checklist

Before submitting a pull request containing UI changes:

- [ ] Existing CSS variables have been reused where appropriate.
- [ ] Buttons use the correct variant.
- [ ] Typography and spacing are consistent with the design system.
- [ ] Components work across different screen sizes.
- [ ] Interactive elements are keyboard accessible.
- [ ] Colour contrast has been considered.
- [ ] Component-specific styles are kept separate from global styles.
- [ ] Any changes to the design system are reflected in this documentation.

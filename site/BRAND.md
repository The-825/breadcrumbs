# Breadcrumbs web visual system

Status: ships with the public site. The tokens live in `app.css` and extend the
established 825 and Architect's Sandbox visual language to Breadcrumbs. The site reads
as dark ink on paper, with forest kept for the header, the front-page band and the footer
(D-100).

## Palette

| Token | Value | Use |
|---|---|---|
| Paper | `#faf7ef` | Page ground |
| Surface | `#fffefa` | Cards, forms and the sample note |
| Wash | `#e6efe4` | Filter bars and badges |
| Ink | `#1d3a2e` | Body text |
| Forest | `#1b4332` | Header, front-page band, footer, headings and code blocks |
| Jade | `#2d6a4f` | Links and main buttons |
| Antique gold | `#c79a3f` | Rules, borders and the crumbs. Never text on paper |
| Bright gold | `#dcb661` | The main button and brand word on forest |
| Deep gold | `#7d5a17` | Small gold text on paper |
| Ivory | `#f4f1e8` | Text on forest |

## Type

- Georgia is the editorial display face for the brand and headings.
- Arial is the working face for navigation, body copy, forms, and tables.
- Reading text stops near 70 characters a line. Labels use sentence case.

## Shape and interaction

- The one decorative element is the trail of dots. It marks the four lines of the
  front-page note and leads the intro clip and its cover. Keep it to those places.
- The front page gives the shared memory first, then what grew from it. Lookup rows start
  from the reader's problem, then name the file that answers it.
- Corners are restrained rather than pill-heavy.
- The phone menu is a native popover and needs no script. Without popover support every
  link stays visible.

## Accessibility

- Text and its background meet a 4.5 to 1 contrast ratio on the six main pages.
- Focus stays visible on both grounds: deep gold on paper, pale gold on forest.
- Buttons and menu links are at least 44 pixels tall. No main page scrolls sideways at
  320 pixels.
- Reduced-motion preferences disable smooth scrolling.

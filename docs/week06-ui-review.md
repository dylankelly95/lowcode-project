# Week 6 UI & Accessibility Review


## Nielsen's 10 Usability Heuristics ("Before" Evaluation)

| # | Heuristic | Score (1–5) | One Line of Evidence |
|---|---|---|---|
| 1 | Visibility of system status |3|There is an up to date overview on the user's homepage but it doesn't look great. Meaning there are no nice colours, buttons or graphics to catch the user's eye. |
| 2 | Match between system and the real world |4|Simple but is logical and follows real world conventions|
| 3 | User control and freedom |4|Currently have a cancel button for new work items but could try add an undo button|
| 4 | Consistency and standards |5|Follows expected conventions|
| 5 | Error prevention |4|Error messages state what field needs to be filled in if they haven't been filled in|
| 6 | Recognition rather than recall |3|Page titles are visible so you know what area you're in|
| 7 | Flexibility and efficiency of use |2|Works fine but no shortcuts are implemented|
| 8 | Aesthetic and minimalist design |3|It's minimal but too minimal at the moment. Meaning I need to add more detail, aesthetically pleaseing UI and UX. |
| 9 | Help users recognize, diagnose, and recover from errors |5|Currently use the traditional red error message visual. Doesn't give feedback when you create a new project though.|
| 10 | Help and documentation |0|No help or beginngers guide currently|


## UI Specification
- **Brand & Surface System:** Renamed to **Artfolio** with Arbutus golden-yellow (`#FBBF00`) primary brand accents and a 3-state **Light / Dark / Auto** theme toggle persisted in `localStorage` without flash on reload.
- **Mobile-First Responsive Grid:** Single-column layout under `640px` (`sm:`), expanding to a two-column card grid above `640px` (`grid-cols-1 sm:grid-cols-2`), usable at `375px` width and `200%` browser zoom without horizontal overflow.
- **Framework:** Tailwind CSS utility classes loaded via Play CDN with custom `arbutus` colour tokens and `darkMode: 'class'`.
- **Semantic HTML5 Landmarks:** Every page uses `<header>`, `<nav>`, `<main id="main-content">`, and `<footer>`, plus a keyboard-accessible "Skip to main content" link.
- **Explicit Form Labels:** Every `<input>`, `<select>`, and `<textarea>` has a matching `<label for="...">` attribute (never relying on placeholders alone) and clear `aria-describedby` helper hints.
- **Status & Media Badges:** Project categories (`category_medium`) and work media types (`file_type`) render as high-contrast pill badges combining colour, border, and explicit text labels (colour is never the sole signal).
- **Single Primary Action:** One visually distinct primary CTA button (`bg-arbutus text-neutral-950 font-semibold`) appears per view; secondary actions use muted bordered controls.
- **Keyboard & Focus Visibility:** All links, buttons, theme controls, and inputs have visible `focus-visible:ring-2 focus-visible:ring-arbutus` outlines and full keyboard operability.
- **4.5:1 Contrast Floor:** Body text (`neutral-900` on `neutral-50` in light mode; `neutral-100` on `neutral-950` in dark mode) exceeds `14:1` contrast; primary buttons (`#0A0A0A` on `#FBBF00`) achieve `12.5:1`; interactive text links use high-contrast amber (`amber-700` light / `arbutus` `#FBBF00` dark) exceeding `4.5:1`.

v
## 1. Heuristic Evaluation (Before vs. After Redesign)

Before changing any code, I reviewed the original plain-HTML version of Artfolio against Nielsen's 10 usability heuristics. After redesigning the templates with Tailwind CSS, Arbutus branding (`#FBBF00`), inline music players, and accessibility fixes, I scored the app again to make sure nothing got worse.

| Heuristic | Before (1–5) | After (1–5) | What Changed |
| :--- | :---: | :---: | :--- |
| **1. Visibility of system status** | 2 | 5 | The active page is now highlighted in the top bar, the Light/Dark/Auto switcher shows which theme is active, and creating a project or work item pops up a dismissible green pill (`✓ '<Title>' has been created.`). |
| **2. Match between system and the real world** | 3 | 5 | Renamed **Home** to **My Portfolio**, added a **Built for Artists** studio landing page (`/`), and added playable mini-players for Spotify, Apple Music, YouTube, SoundCloud, Tidal, and Deezer with cover art instead of plain text links. |
| **3. User control and freedom** | 3 | 5 | Added clear `← Back` links and `Cancel` buttons on forms, close (`×`) buttons on notification pills, and automatic pausing so two songs don't play over each other. |
| **4. Consistency and standards** | 2 | 5 | Styled every page through `base.html` with the same Arbutus yellow buttons, card layout, spacing, and form labels. |
| **5. Error prevention** | 2 | 4 | Added `required` fields, URL validation on media links, placeholder options on dropdowns (`Select a project...`, `Select a media format...`) so users don't submit the wrong default by accident, and a prompt to create a project first if none exist. |
| **6. Recognition rather than recall** | 3 | 5 | Added clear examples inside form boxes (like `e.g., Midnight Analog EP`) and short helper notes below every input so users know what to type without guessing. |
| **7. Flexibility and efficiency of use** | 2 | 4 | Added a keyboard skip link at the top of the page, full `Tab` navigation, and inline playback directly on cards so visitors can listen without clicking into separate detail pages. |
| **8. Aesthetic and minimalist design** | 2 | 5 | Replaced raw unstyled HTML with clean responsive cards, trimmed empty gaps under the audio players, and added Light, Dark, and Auto modes. |
| **9. Help users recognize, diagnose, and recover from errors** | 3 | 4 | Kept clear error banners when required fields are missing or a database rule fails, styled in amber so they stand out from green success messages. |
| **10. Help and documentation** | 2 | 4 | Added a short overview of what Artfolio does on the landing page, along with clear field descriptions across both forms. |

### Did Anything Get Worse? (Stretch Check)
Yes—right after the initial Tailwind redesign, **Visibility of system status** actually dipped. Plain flash messages blended into the dark background without clearly showing whether an action succeeded or failed, and pre-selected dropdowns caused macOS VoiceOver to read the selected option before the box title. Adding green `✓` confirmation pills and fixing the `aria-labelledby` / `aria-describedby` order on form fields resolved both issues.

---

## 2. Accessibility Checks (Lab Block 2)

### 1. Keyboard-Only Navigation
I put the mouse away and tabbed through the entire app (`/`, `/portfolio`, `/projects`, `/projects/new`, `/work`, and `/work/new`).
- **Result:** Passed. Pressing `Tab` first reveals the **Skip to main content** link. Every navigation link, theme button, input box, dropdown, and submit button can be reached and operated with the keyboard, with a clear yellow focus outline showing where you are at all times.

### 2. Colour Contrast
I inspected body text, helper descriptions, and accent links in Chrome DevTools across both Light and Dark modes.
- **Result:** Passed. All body text and captions cleared the **4.5:1** WCAG AA minimum with green checkmarks in DevTools (ranging from roughly **7:1** on muted helper text up to **16:1–18:1** on main text and **11.1:1** on dark text over Arbutus yellow buttons).

### 3. Landmarks, Labels & Screen Reader Order
I checked the HTML structure in DevTools Elements and tested the forms using macOS VoiceOver (`Cmd + F5`).
- **Result:** Passed.
  - The layout uses semantic `<header>`, `<nav>`, `<main id="main-content">`, and `<footer>` landmarks.
  - Every input, dropdown, and text area has a visible `<label>` linked to it, plus a helper description underneath.
  - After adjusting `aria-labelledby` and `aria-describedby` on the dropdowns, VoiceOver reads each field in the same natural order: **Field Title → Current Value or Placeholder → Required State → Helper Description**.

### 4. Mobile Width (375px) & 200% Zoom
I tested the pages at `375px` wide in DevTools Device Mode and zoomed the desktop browser to `200%`.
- **Result:** Passed. Multi-column grids stack cleanly into a single column, the header wraps without overlapping, and embedded audio players resize cleanly with no horizontal scrolling or cut-off text.

---

## 3. Issues Caught & Fixed During Testing
- **Blank space under audio embeds:** Trimmed each platform's iframe to its exact single-track height (`80px` for Spotify, `150px` for Apple Music, `166px` for SoundCloud, `90px` for Deezer, `150px` for Tidal) and stopped shorter cards from stretching to match taller ones.
- **Two songs playing at once:** Added a small script in `base.html` that tracks which player is active and pauses or resets it whenever you click another track.
- **VoiceOver reading dropdown options before the label:** Added a disabled placeholder option at the top of each dropdown and separated `aria-labelledby` (the title) from `aria-describedby` (the helper text below).
- **Hard-to-see calendar icon in Dark mode:** Added `dark:[color-scheme:dark]` to the Release Date input so the browser draws a white calendar icon on dark backgrounds.

---

## 4. What Could Not Be Fixed and Why
- **Buttons inside third-party music embeds:** The Spotify, Apple Music, YouTube, SoundCloud, Tidal, and Deezer players load inside cross-origin `<iframe>` tags. Because browsers block outside sites from modifying cross-origin iframes for security reasons, I cannot change the internal button contrast or screen-reader labels inside those players. To make sure users aren't stuck, every iframe has a descriptive `title` attribute and a direct external link underneath to open the track in the native app or site.
- **Browser date-picker popup layout:** While `dark:[color-scheme:dark]` makes the calendar icon clearly visible in Dark mode, the popup calendar grid itself is controlled by the user's operating system and browser.

---

## 5. Screenshots
- **Before redesign:** `docs/artfolio/img/Artfolio_BEFORE` 
- **After redesign (Light mode, Dark mode, 375px mobile, and green confirmation pill):** `docs/artfolio/img/Artfolio_AFTER`
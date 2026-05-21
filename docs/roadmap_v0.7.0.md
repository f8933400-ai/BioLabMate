# BioLabMate v0.7.0-dev Roadmap

## Goal

v0.7.0-dev adds a bilingual interface option for Chinese and English users. The goal is to make BioLabMate easier to present in overseas applications, interviews, and portfolio reviews while keeping the undergraduate lab workflow simple.

## Planned Scope

- Add a language selector in the main window or About/settings area:
  - `中文`
  - `English`
- Default language should remain Chinese for the current student workflow.
- Support switching visible UI labels without changing saved experiment data or calculation results.
- Localize core UI surfaces first:
  - left navigation labels
  - page titles
  - button text
  - form labels
  - result summary labels
  - friendly validation messages
  - About page boundary statement
  - Colony Counter quick-count status
- Keep scientific field names stable where appropriate:
  - `CFU/mL`
  - `OD600`
  - `PCR`
  - `R²`
  - `colony_id`
  - `auto_count`
  - `corrected_count`
- Add a small translation layer instead of hard-coding two versions of every widget.
- Store the selected language in local user settings if practical.
- Exported Excel sheet names may remain stable in English for compatibility, but user-facing notes can be localized.

## Suggested Implementation Plan

1. Add `src/i18n.py` with:
   - supported language constants
   - translation dictionary
   - `tr(key, language)` helper
   - fallback behavior when a key is missing
2. Add a lightweight settings helper for the selected language.
3. Add a language selector to the main window header or About/settings area.
4. Refactor one page first, preferably About or Colony Counter, to validate the pattern.
5. Expand translations module by module:
   - MainWindow navigation
   - About
   - Colony Counter
   - Dilution
   - CFU
   - Standard Curve
   - PCR
   - Plate / Lane Map
   - History
6. Add tests for:
   - translation fallback
   - supported language switching
   - MainWindow navigation labels in Chinese and English
   - Colony Counter quick status in Chinese and English

## Out Of Scope

- Changing calculation formulas.
- Translating stored historical records retroactively.
- Adding cloud accounts or user profiles.
- Full regulatory localization.
- Replacing the current desktop app framework.

## Validation Plan

- Run `python -m pytest`.
- Run `python -m compileall src tests app.py`.
- Smoke-test MainWindow in both languages.
- Manually verify that switching language does not clear user-entered values.
- Manually verify that saved history and Excel export still work after switching language.
- Keep Windows validation pending unless tested on a real Windows machine or GitHub Actions is configured later.

## Product Principle

The language selector should make the app easier to understand, not more complex. Chinese remains the default student-facing mode; English should help portfolio review, overseas study applications, and interviews.

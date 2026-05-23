# BioLabMate v0.7.0-dev Roadmap

## Goal

v0.7.0-dev adds a bilingual interface option for Chinese and English users. The goal is to make BioLabMate easier to present in overseas applications, interviews, and portfolio reviews while keeping the undergraduate lab workflow simple.

## Planned Scope

- Add a language selector in the main window header:
  - `中文`
  - `English`
- Default language should remain Chinese for the current student workflow.
- Support switching visible UI labels without changing saved experiment data or calculation results.
- Localize core UI surfaces first:
  - left navigation labels: completed in first pass
  - About page boundary statement: completed in first pass
  - Colony Counter quick-count entry and status: completed in first pass
  - Dilution page title, group titles, form labels, buttons, result summaries, friendly validation messages, and save/export prompts: completed in second pass
  - CFU page title, experiment info, table headers, buttons, result summaries, save/export prompts, and friendly validation messages: completed in third pass
  - Standard Curve page title, experiment info, standard/unknown tables, buttons, chart prompt, result summaries, save/export prompts, and friendly validation messages: completed in fourth pass
  - PCR Master Mix page title, experiment info, reaction parameters, component volume inputs, buttons, result summaries, save/export prompts, and friendly validation messages: completed in fifth pass
  - Plate / Lane Map page title, experiment info, 96-well plate mode, gel lane map mode, map controls, result summaries, warnings, and friendly validation messages: completed in sixth pass
  - History page title, experiment type filter, table headers, detail sections, re-export prompts, and friendly messages: completed in seventh pass
  - release-candidate QA for bilingual startup, page switching, input preservation, History re-export, and packaging: completed in RC pass
- Keep scientific field names stable where appropriate:
  - `CFU/mL`
  - `SD`
  - `CV`
  - `sample_id`
  - `dilution_factor`
  - `plated_volume_ml`
  - `slope`
  - `intercept`
  - `C1V1 = C2V2`
  - `absorbance`
  - `concentration`
  - `OD600`
  - `PCR`
  - `master mix`
  - `buffer`
  - `dNTP`
  - `primer`
  - `polymerase`
  - `template`
  - `water`
  - `overage`
  - `uL`
  - `well`
  - `lane`
  - `role`
  - `replicate`
  - `Blank`
  - `Positive Control`
  - `Negative Control`
  - `Marker / Ladder`
  - `expected_size_bp`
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
   - Status: completed.
2. Add a lightweight settings helper for the selected language.
   - Status: completed with local user settings.
3. Add a language selector to the main window header or About/settings area.
   - Status: completed in the main window header.
4. Refactor one page first, preferably About or Colony Counter, to validate the pattern.
   - Status: completed for About and Colony Counter quick workflow.
5. Expand translations module by module:
   - MainWindow navigation
     - Status: completed.
   - About
     - Status: completed.
   - Colony Counter
     - Status: completed for the student-facing quick workflow, advanced controls, status, preview labels, and core messages.
   - Dilution
     - Status: completed as the second-pass full-module example.
   - CFU
     - Status: completed in the third pass.
   - Standard Curve
     - Status: completed in the fourth pass.
   - PCR
     - Status: completed in the fifth pass.
   - Plate / Lane Map
     - Status: completed in the sixth pass.
   - History
     - Status: completed in the seventh pass.
6. Add tests for:
   - translation fallback
   - supported language switching
   - MainWindow navigation labels in Chinese and English
   - Colony Counter quick status in Chinese and English
   - Dilution Chinese/English labels, input preservation, and English error prompts
   - CFU Chinese/English labels, table input preservation, result rerendering, and English error prompts
   - Standard Curve Chinese/English labels, table and notes preservation, result rerendering, and English error prompts
   - PCR Chinese/English labels, reaction/component input preservation, result rerendering, and English error prompts
   - Plate / Lane Map Chinese/English labels, mode preservation, map result preservation, result rerendering, and English error prompts
   - History Chinese/English labels, stable all-filter data, selected record preservation, re-export prompts, and unchanged Excel output
   - MainWindow Chinese/English startup smoke, every-page navigation smoke, one-page input/result preservation smoke, and shared numeric-validation fallback
   - Status: completed.

## Current Implementation Notes

- Chinese remains the default UI language.
- The selected language is stored locally with `QSettings`.
- The main window updates visible labels in place, so switching language does not recreate pages or clear current user input.
- First-pass English coverage was intentionally scoped to navigation, About, and the Colony Counter quick-count workflow.
- Second-pass English coverage uses Dilution as the first complete module example.
- Third-pass English coverage localizes CFU while keeping table data in place during language switching.
- Fourth-pass English coverage localizes Standard Curve and rerenders calculated results after language switching.
- Fifth-pass English coverage localizes PCR Master Mix and rerenders calculated master mix results after language switching.
- Sixth-pass English coverage localizes Plate / Lane Map and rerenders generated plate/lane planning results after language switching.
- Seventh-pass English coverage localizes History and keeps filter state, selected records, detail sections, and re-export payloads stable across language switching.
- Release-candidate QA confirms `MainWindow(language="zh")` and `MainWindow(language="en")` both start offscreen, all 8 pages can be selected, and a calculated Dilution result remains present after language switching.
- `src.utils.friendly_float()` now accepts an optional language argument so future shared numeric-validation callers do not leak Chinese fallback text into English UI.
- Scientific and data fields remain stable: `CFU/mL`, `SD`, `CV`, `sample_id`, `dilution_factor`, `plated_volume_ml`, `slope`, `intercept`, `R²`, `absorbance`, `concentration`, `C1V1 = C2V2`, `PCR`, `master mix`, `buffer`, `dNTP`, `primer`, `polymerase`, `template`, `water`, `overage`, `uL`, `well`, `lane`, `role`, `replicate`, `Blank`, `Positive Control`, `Negative Control`, `Marker / Ladder`, `expected_size_bp`, `OD600`, `colony_id`, `auto_count`, and `corrected_count`.
- History re-export continues to use stable workbook sheet names: `Experiment_Info`, `Input_Data`, `Calculation_Result`, and `Notes`.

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

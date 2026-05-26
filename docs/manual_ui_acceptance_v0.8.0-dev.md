# BioLabMate v0.8.0-dev Manual UI Acceptance Checklist

This checklist is for visible macOS desktop acceptance of the v0.8.0-dev local candidate. Automated tests and offscreen smoke tests are necessary, but they do not replace opening the packaged desktop app and clicking through the interface.

BioLabMate remains a local undergraduate learning and portfolio tool. It does not replace laboratory SOP, GMP, LIMS, formal QC, online BLAST, professional primer design software, or authorized human review.

## Test Build

- Candidate branch: `v0.8.0-dev`
- Candidate package: `release_artifacts/BioLabMate-v0.8.0-dev-macos.zip`
- Packaged app path after unzip: `BioLabMate/BioLabMate`
- Demo data: simulated only
- Windows validation: pending
- GitHub Actions Windows CI: pending because the project is not being uploaded to GitHub

## Startup And Window

- [ ] Open the packaged BioLabMate app from the v0.8.0-dev zip.
- [ ] Confirm the top title shows `BioLabMate`.
- [ ] Confirm the app opens in Chinese by default.
- [ ] Resize to approximately `900 x 600` and confirm all pages remain usable with scroll bars.
- [ ] Resize to a larger window and confirm tables/previews remain readable.
- [ ] Confirm the left navigation has 9 pages:
  - 配液与稀释
  - 微生物 CFU
  - 标准曲线
  - PCR Master Mix
  - Primer / DNA Helper
  - Plate / Lane Map
  - Colony Counter
  - 实验历史
  - About

## Language Switching

- [ ] Switch to `English`.
- [ ] Confirm navigation changes to `Dilution`, `Microbial CFU`, `Standard Curve`, `PCR Master Mix`, `Primer / DNA Helper`, `Plate / Lane Map`, `Colony Counter`, `History`, and `About`.
- [ ] Type into at least one field on Primer / DNA Helper, switch language, and confirm the input remains.
- [ ] Run one calculation, switch language, and confirm result text rerenders without losing calculated data.
- [ ] Confirm scientific fields remain stable, including `GC%`, `AT%`, `Tm`, `forward primer`, `reverse primer`, `reverse complement`, `CFU/mL`, `R²`, `sample_id`, `well`, `lane`, `colony_id`, `auto_count`, and `corrected_count`.

## Primer / DNA Helper

- [ ] Open Primer / DNA Helper.
- [ ] Enter a forward primer sequence with spaces or line breaks.
- [ ] Optionally enter a reverse primer sequence.
- [ ] Run the calculation.
- [ ] Confirm the result shows sequence length, GC%, AT%, reverse complement, simple Tm, warning text, and primer dilution volumes.
- [ ] Confirm the Tm text is described as a simple estimate, not formal primer design.
- [ ] Confirm invalid bases outside `A/T/G/C/N` show a friendly error.
- [ ] Confirm target working concentration greater than stock concentration shows a friendly error.
- [ ] Save the Primer / DNA Helper record to History.
- [ ] Export the Primer / DNA Helper Excel report and confirm it opens with `Experiment_Info`, `Input_Data`, `Calculation_Result`, and `Notes`.

## Colony Counter Quick Mode

- [ ] Open Colony Counter.
- [ ] Confirm the first tab is the quick counting workflow.
- [ ] Load `demo_data/colony_counter_demo.png`.
- [ ] Confirm the app immediately produces `auto_count`, `corrected_count`, `CFU/mL`, and `image_quality_flag`.
- [ ] Confirm the demo image gives `auto_count=8` and `image_quality_flag=Good`.
- [ ] Confirm the original image, mask preview, and overlay preview are visible after scrolling if needed.
- [ ] Confirm the quick review hint reminds the user that candidate counts need human review.

## Colony Counter Advanced Settings

- [ ] Open `高级设置` / `Advanced Settings`.
- [ ] Confirm threshold, polarity, blur, area/circularity, watershed, ROI, removed `colony_id`, and manual added count remain in the second-level tab.
- [ ] Confirm ROI mode offers `Full image`, `Auto plate mask`, and `Manual rectangle`.
- [ ] Test `Manual rectangle` with numeric `x`, `y`, `width`, and `height`.
- [ ] Confirm the mask preview only counts the active ROI.
- [ ] Confirm overlay preview shows an ROI boundary.
- [ ] Try an out-of-bounds rectangle and confirm a friendly warning.
- [ ] Export overlay PNG and confirm it opens with numbered candidates and ROI marking.
- [ ] Export Colony Counter Excel and confirm it includes `Detection_Settings`, `Colony_Table`, `CFU_Result`, and `Notes`.

## History

- [ ] Open 实验历史 / History.
- [ ] Confirm saved Primer / DNA Helper and Colony Counter records appear.
- [ ] Filter by `Primer / DNA Helper`.
- [ ] Select a record and confirm input data, calculation result, notes, and attachment/path sections are readable.
- [ ] Filter by `Colony Counter`.
- [ ] Select a record and confirm ROI settings and count payload are visible in details.
- [ ] Re-export an Excel report from History and confirm it opens.

## About And Boundary Statement

- [ ] Open About.
- [ ] Confirm the page states BioLabMate is for learning and portfolio demonstration.
- [ ] Confirm demo data are simulated.
- [ ] Confirm the app does not replace SOP, GMP, LIMS, formal QC, or authorized review.
- [ ] Confirm results require human checking.

## Acceptance Result

- [ ] Visible macOS packaged app acceptance passed.
- [ ] Any bugs found during visible acceptance are listed below and fixed before final local demo use.

Notes:

- Pending: Windows real-machine validation.
- Pending: Windows CI/artifact because this project is not being uploaded to GitHub.

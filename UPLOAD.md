# Upload to GitHub (browser)

Create a **private** repository named `organ-chip-cell-tracking` on your account (faateemz), then upload through **Add file → Upload files**. Check each folder on GitHub afterwards.

## Files to upload

1. In the repository root:
   - `README.md`
   - `REPORT.md`
   - `run_tracking.py`
   - `requirements.txt`
   - `UPLOAD.md` (optional; you may delete it after upload)
2. In a folder named `src`: `src/synthetic.py` and `src/tracking.py` (create the folder by typing `src/placeholder.txt` as a new file first, then delete the placeholder).
3. In a folder named `tests`: `tests/test_tracking.py`.
4. In a folder named `results`:
   - `results/tracking_summary.csv`
   - `results/tracking.png`

## Check after upload

The README should show the tracking figure. A broken image means the `results` folder is missing or misnamed.

## Run on your laptop

Follow the **Setup** and **Run** sections of the README. Confirm that `results/tracking_summary.csv` gives the same numbers as the REPORT.md table.

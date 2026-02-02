# AI Medical Report Pipeline

## Description
Processes medical reports to extract patient information, test results, and generate summaries and abnormalities.

## How to Run
1. Place input reports in the 'input/' folder
2. Run: python your_code.py
3. Outputs are saved in the 'output/' folder

## Inputs
- input/report1.txt, report2.txt ...

## Outputs
- output/report1.json
- output/report1_summary.txt
- output/report1_issues.txt

## Notes
- Missing age/gender will be empty
- Unknown test values are labeled "UNKNOWN"
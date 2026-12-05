# RG1 Stock Report Automation

One-click automation for a daily ERP stock report.

## Problem
Every day, the RG1 Stock Trial report has to be run in the ERP (SofgenERP, opened through Windows Remote Desktop), exported to Excel, and pasted into a Google Sheet — around 400 rows, fully manual.

## Solution
A small Python package on the user's laptop:
1. Opens the Remote Desktop connection to the ERP server
2. Replays the recorded click steps and logs in with credentials stored locally, encrypted with Windows DPAPI (they never leave the laptop)
3. Runs the report for the current month, exports it and copies the data
4. Validates the clipboard data (header and row-count checks — wrong data is never pasted)
5. Sends it to a Google Apps Script web app that writes it into the Google Sheet

## Tech
Python • pyautogui • pynput • Windows DPAPI • Google Apps Script • Google Sheets

## Status
Working prototype — being refined into a fully keyboard-driven one-button flow.

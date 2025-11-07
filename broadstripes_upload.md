---
date: 2024-01-01
author: Lucas Myers
title: Broadstripes upload instructions
---

# Introduction

This document details the process of using the payroll data from HR to 1) update information on existing people and 2) upload new people in Broadstripes.
Broadly this involves downloading all graduate assistant data from Broadstripes, merging it with new HR data somehow, processing it, and then reuploading to Broadstripes.

The general steps are as follows:

1. Get (new) HR data and Broadstripes data
2. Clean HR and merge with Broadstripes data
    - Gives two spreadsheets, people on HR but not Broadstripes (new), and people on both (old) 
3. Upload old and new people to Broadstripes.
4. Use people search to get UMN email for new people, upload to Broadstripes.

Check the [Data structures](#data-structures) section for an example of what all the data should look like after downloads/before uploads.

**Note**: For sake of uniformity we prefix all data files with the date of the upload, e.g. `2024_06_29_HR_data.csv`.
These are saved in the `data/` folder, and we refer to them in this documentation with `YYYY_MM_DD` as the prefix.
For example, when referring to the intial HR data, we say `data/YYYY_MM_DD_HR_data.csv` with the understanding that users will replace the prefix with their specific date, and their current directory is the base directory of this repository (i.e. `glu-sw`).

# I. Getting and merging HR and Broadstripes data

## Download and clean HR data

1. Go to <https://myu.umn.edu> and click the following links: `MYU -> Key Links -> Reporting Center -> Human Resources -> Workforce Analysis -> Compensation -> Employee NHBR Job Code Average Salary`. 
*Note*: Loading the Employee NHBR Job Code Average Salary page may throw an error message. If it does, clear your browser cookies
*Note*: If for whatever reason you cannot access the Reporting Center ask someone else to access it and share the data with you.
2. <details>
    <summary>Under <code>Job Code - Job Title</code> select the down arrow and then the search option and select all job codes starting in 95, i.e. <code>95XX</code>.</summary>
    <img src="figures/hr_job_code_search.png" alt="Human Resources job code search">
   </details>
   <details>
    <summary>This can be done with <code>Name: Starts</code> and then <code>95</code> in the textbox and then clicking on the double arrows (>>) and then click <code>OK</code>.</summary>
    <img src="figures/hr_95xx_search.png" alt="Human Resources 95XX job code search">
   </details>
3. Scroll to the bottom and select `export -> data -> CSV` to export as a csv. 
The file will appear in your downloads folder.
Move and rename the file so that it reads `data/YYYY_MM_DD_HR_data.csv`.
4. Run script to clean HR data with:
``` bash
python scripts/clean_hr_data.py --filename data/YYYY_MM_DD_HR_data.csv --output_filename data/YYYY_MM_DD_HR_data_cleaned.csv
```

## Download Broadstripes data

1. <details>
    <summary>Search <code>emplid=any</code> in Broadstripes</summary>
    <img src="figures/emplid_any_search.png" alt="Employee ID any search">
   </details>
2. <details>
    <summary>Set layout to <code>layout=IDs</code> and select <code>all</code></summary>
    <img src="figures/IDs_layout.png" alt="IDs layout">
   </details>
3. <details>
    <summary>Export as a csv via <code>Reports -> Spreadsheet (CSV)</code></summary>
    <img src="figures/report_spreadsheet_menu.png" alt="Report spreadhseet menu">
   </details>
4. <details>
    <summary>You'll be taken to a <code>Spreadsheet Options</code> popout. Click generate and wait for the data to download, it might take a while. Save as <code>data/YYYY_MM_DD_BS_data.csv</code></summary>
    <img src="figures/spreadsheet_export_options.png" alt="Spreadsheet export options">
   </details>
 
## Merge HR and Broadstripes data

1. Run script to merge HR data with Broadstripes data:
``` bash
python scripts/merge_hr_and_broadstripes_data.py --hr_filename data/YYYY_MM_DD_HR_data_cleaned.csv --broadstripes_filename data/YYYY_MM_DD_BS_data.csv --preexisting_people_filename data/YYYY_MM_DD_preexisting_people.csv --new_people_filename data/YYYY_MM_DD_new_people.csv --current_bargaining_unit_code BUS25
```

# II. Updating pre-existing people in Broadstripes

## Prepare Broadstripes for upload

**Note:** Prior to this step, notify the Contract Action Team (CAT) that you're doing this. A message in the relevant Slack channel to the effect of "Do not modify anything in Broadstripes for the next hour or so -- we are doing a data upload". 

1. <details>
    <summary>With <code>emplid=any or employer=any</code> in the searchbar, hit <code>all</code></summary>
    <img src="figures/emplid_any_employee_any_all.png" alt="Employee ID search any, select all">
   </details>
2. <details>
    <summary>Select <code>Actions -> Terminate employment</code></summary>
    <img src="figures/actions_terminate_employment.png" alt="Terminate employment menu">
    <img src="figures/terminate_employment.png" alt="Terminate employment">
   </details>
3. <details>
    <summary>Check that you are done by searching <code>employer=any</code> (you should get nothing)</summary>
    <img src="figures/employer_any_none.png" alt="Employer any search no results">
   </details>
4. <details>
    <summary>Make a custom field for current bargaining unit</summary>
    <img src="figures/settings_custom_fields.png" alt="Custom fields settings">
    <img src="figures/custom_fields.png" alt="New custom field">
   </details>

    - `Settings -> Custom fields -> + New`

   <details>
    <summary>Select appropriate values for new custom field</summary>
    <img src="figures/new_custom_field.png" alt="New custom field">
   </details>

    - Set the name appropriately -- for example, `BUF23` stands for "Bargaining unit Fall 23", `BUS23` for spring, etc.
   - Set `Field Type` to `Check box`
   - Select `Save Custom Field`

## Upload data into Broadstripes

1. <details>
    <summary><code>Settings -> Data Imports -> + New</code> -- name at your discretion</summary>
    <img src="figures/settings_data_imports.png" alt="Settings data imports">
    <img src="figures/new_data_upload.png" alt="New custom field buttom">
   </details>
2. Upload `data/YYYY_MM_DD_preexisting_people.csv`
3. <details>
    <summary>Define data mappings</summary>
    <img src="figures/data_mappings.png">
   </details>

    - Merge on `Broadstripes ID` (check `Match?` box)
    - Update jobcode, job title, first name, last name, emplid, dept, employer
    - Skip updating glu_id (check the skip box)

4. <details>
    <summary>Configure data upload</summary>
    <img src="figures/import_configuration_old_people.png" alt="Old people import configuration">
   </details>
    
    - `Unmatched records -> skip` them and make the data available for download. Everyone being uploaded should already exist on Broadstripes with an ID. If there are any unresolved names, something very bad has happened, so you will need to figure that out.
    - <details>
        <summary><code>Preview</code> to check mapping to make sure that it looks somewhat normal (scroll through the various depts. A few of the errors are just HR issues)</summary>
        <img src="figures/preview_results_new_people.png" alt="Preview results"
      </details>

    - Hit submit
5. Check that everything looks normal
6. Set bargaining unit custom field for everyone with an employer
    - Search `employer=any` and select `all`
    - <details>
        <summary>Go to <code>Actions -> set custom field</code></summary>
        <img src="figures/actions_set_custom_field.png" alt="Set custom field">
      </details>

    - <details>
        <summary>Select field corresponding to current BU, set the value, and update</summary>
        <img src="figures/set_custom_field.png" alt="Set custom field>
      </details> 
    -
7. Reload to check it worked

# III. Uploading new people to Broadstripes

1. <details>
    <summary><code>Settings -> Data Imports -> + New</code> -- name at your discretion</summary>
    <img src="figures/settings_data_imports.png" alt="Settings data imports">
    <img src="figures/new_data_upload.png" alt="New custom field buttom">
   </details>
2. <details>
    <summary>Upload <code>data/YYYY_MM_DD_new_people.csv</code></summary>
    <img src="figures/upload_data_file.png" alt="Upload data file">
    <img src="figures/new_people_upload.png" alt="New people upload">
   </details>
3. <details>
    <summary>Update <code>job code</code>, and <code>job title</code>, skip nickname and middle name, and don’t do anything with the duplicates.</summary>
    <img src="figures/new_people_fields.png" alt="New people fields">
   </details>
6. <details>
    <summary>Hit <code>Preview</code>, check that the map looks normal.</summary>
    <img src="figures/new_people_preview.png" alt="Preview button">
   </details>
7. <details>
    <summary>Check that number of organizations updated/created seems normal (a few created, a ton updated)</summary>
    <img src="figures/new_people_preview_output.png" alt="New people fields">
   </details>
8. <details>
    <summary>Configuration screen will come up. Check mapping to make sure that it looks somewhat normal (scroll through the various depts. A few of the errors are just HR issues)</summary>
    <img src="figures/new_people_mappings.png" alt="New people mappings">
   </details>
9. Hit submit
10. Wait for it to run. After it runs it will create the hierarchy.
11. Click on the #.
12. <details>
     <summary>Go to <code>Actions -> set custom field</code></summary>
     <img src="figures/actions_set_custom_field.png" alt="Set custom field">
    </details>
13. Check `all` (top left)
14. <details>
     <summary>Select field corresponding to current BU, set the value, and update</summary>
     <img src="figures/set_custom_field.png" alt="Set custom field>
    </details> 
14. Reload to check it worked
15. **TODO** We should write a script to deal with duplicates. As I understand it, those are people who were not in the BU but for whom entries were created manually. If this is the case they shouldn't have an emplid, so we should just fuzzy search the new people for old people without emplid.

# IV. Getting email and department information for new people

## Downloading new people from Broadstripes

1. Search `umn_glu_id_id=none and buf23=yes` (or whatever the current bargaining unit field is)
2. Select `layout=IDs` and select `all`
3. Export as a csv via `Reports -> Spreadsheet (CSV)`.
Save as `data/YYYY_MM_DD_people_to_scrape.csv`.

## Get emails and departments from scraping script

1. Run scraping code:
``` bash
python3 scripts/scrape_people_search_by_name.py --data_filename data/YYYY_MM_DD_people_to_scrape.csv --wait_time 1
```
**Note:** After a few seconds a browser window will open asking you to log into your UMN account. This is normal, log in and the code will run normally. DO NOT CLOSE THE BROWSER

2. Check that the output files `DD-MM-YYYY-hh-mm-ss-umn-directory-data.csv` and `DD-MM-YYYY-hh-mm-ss-unresolved-names.csv` have been created in the main directory.
3. If `DD-MM-YYYY-hh-mm-ss-unresolved-names.csv` has not been created skip to uploading the data back into broadstripes.
4. You'll have to manually fill in the data for the unresolved names. Open `DD_MM_YYYY-hh-mm-ss-unresolved-names.csv`.
5. Open your browser of choice and go to `https://myaccount.umn.edu/lookup`
6. Go through the unresolved names and look them up. If you can't find them you'll have to do some digging. Finding unresolved names can vary in difficulty so find as much info as you can and fill in their info at the bottom of the `DD-MM-YYYY-hh-mm-ss-umn-directory-data.csv`. You need to include the name and broadstripes id both of which can be found on braodstripes. 
## Upload back into Broadstripes

1. <details>
    <summary><code>Settings -> Data Imports -> + New</code> -- name at your discretion</summary>
    <img src="figures/settings_data_imports.png" alt="Settings data imports">
    <img src="figures/new_data_upload.png" alt="New custom field buttom">
   </details>
2. <details>
    <summary>Upload <code>DD-MM-YYY-hh-mm-ss-umn-directory-data.csv`.</code></summary>
    <img src="figures/upload_data_file.png" alt="Upload data file">
    <img src="figures/scraping_upload.png" alt="New people upload">
   </details>
3. <details>
    <summary>Merge on <code>Broadstripes ID</code> and skip everything except <code>email</code>, <code>enrolled school</code>, and <code>umn_glu_id_id</code></summary>
    <img src="figures/scraping_upload_real.png" alt="Scraping fields">
   </details>
4. <details>
    <summary>Hit <code>Preview</code> and check the number of people updated matches the data rows</summary>
    <img src="figures/scraping_preview.png" alt="Scraping preview">
    <img src="figures/scraping_preview_output.png" alt="Scraping preview output">
   </details>
5. Hit Sumbit
6. Check that everything looks normal
7. You're Done! Let the CAT know that Broadstripes is free.


# Data structures

## HR Data

| Field | Example entry |
|-------|---------------|
| Day Date | 1/1/2024 |
| Normalized Hourly Base Rate | 29.07 |
| Salary Grade | 01 |
| Minimum Hourly Rate | 21.52 |
| Midpoint Hourly Rate | 27.88 |
| Maximum Hourly Rate | 34.24 |
| Compa Ratio | 0 |
| Normalized Annual Base Salary | 0 |
| Calculated Annual P12 | 60465.60 |
| Calculated Annual P10 | 50000.40 |
| Calculated Annual P09 | 45349.20 |
| Emplid | 5219861 |
| Employee Record Number | 0 |
| Job Code - Job Title | 9519 - PhD Candidate Teaching Asst |
| Job Code Start Date | 8/28/2023 |
| Years in Job Code | 0.3 |
| University Start Date | |
| Years at the University | |
| Last Name | Myers |
| First Name | Lucas |
| Paygroup | PLH |
| Empl Class | Graduate Assistants |
| Standard Hours | 20 |
| College/Admin Unit | TIOT - SCIENCE & ENGINEERING, COL OF |
| ZDeptID | Z0289 - CSENG Physics & Astronomy |
| Department | 11140 - CSENG Physics & Astron,Schl of |

## Broadstripes data

| Field | Example entry |
|-------|---------------|
| Broadstripes ID | FHE-371 |
| First Name | Lucas |
| Middle Name | |
| Last Name | Myers |
| Nickname | |
| Title | |
| Employer | CSENG |
| Department | CSENG Physics & Astronomy |
| Classification | PhD Candidate Teaching Asst |
| UMN GLU_ID | myers716 |
| EMPLID | 5219861 |
| Original Sort Order | 3933 |

## Pre-existing people upload

| Field | Example entry |
|-------|---------------|
| First Name (optional) | Lucas |
| Last Name (optional) | Myers |
| Broadstripes ID (match on this) | FHE-371 |
| Emplid (optional) | 5219861 |
| UMN_GLU_IDID (optional) | myers716 |
| Employer | CSENG |
| Department | CSENG Physics & Astronomy |
| Job Code | 9519 |
| Job Title | PhD Candidate Teaching Asst |
| BU Status | yes |

## New people 

| Field | Example entry |
|-------|---------------|
| First Name | Lucas |
| Last Name | Myers |
| Emplid | 5219861 |
| Employer | CSENG |
| Department | CSENG Physics & Astronomy |
| Job Code | 9519 |
| Job Title | PhD Candidate Teaching Asst |
| BU Status | yes |

## New people (emails)

| Field | Example entry |
|-------|---------------|
| First Name (optional) | Lucas |
| Last Name (optional) | Myers |
| Broadstripes ID (match on this) | FHE-371 |
| UMN_GLU_IDID | myers716 |
| Business Email | myers716@umn.edu |

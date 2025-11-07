"""
Takes HR data from UMN as a csv file, and cleans it so it can be merged with Broadstripes data.
Specifically it does the following:
    - Breaks up `ZDeptID` field into `department` and `employer`
    - Breaks up `Job Code - Job Title` into two different fields
    - Drops duplicate names
For example: 
    - Z0289 - CSENG Physics & Astronomy -> department: CSENG Physics & Astronomy, employer: CSENG
    - 9519 - PhD Candidate Teaching Asst -> job code: 9519, job title: PhD Candidate Teaching Asst
"""
import argparse

import pandas as pd

def get_commandline_args():

    desc = 'Takes HR data as a csv file and processes it for merge with Broadstripes data'
    parser = argparse.ArgumentParser(description=desc)

    parser.add_argument('--filename', help='name of csv file to be cleaned')
    parser.add_argument('--output_filename', help='name of output file (must be csv)')
    parser.add_argument('--duluth_only', 
                        action='store_true', 
                        help='whether only duluth campus employees should be included')

    args = parser.parse_args()

    # args.filename = "data/2025_06_03_HR_Data.csv"
    # args.output_filename = "data/2025_06_03_HR_Data_cleaned.csv"


    return args.filename, args.output_filename, args.duluth_only



def get_text_before_dash(text):
    """
    Some text in HR data looks like: Z0289 - CSENG Physics & Astronomy
    This gets everything before the dash.
    """

    before, _, _ = text.partition(' - ')
    return before



def get_text_after_dash(text):
    """
    Some text in HR data looks like: Z0289 - CSENG Physics & Astronomy
    This gets everything after the dash.
    """

    _, _, after = text.partition(' - ')
    return after


def get_first_word_in_text(department):
    """
    `department` field from processed data looks like: CSENG Physics & Astronomy
    The employer is the college acronym, so we get everything before the first space.
    """

    first_word, _, _ = department.partition(' ')
    return first_word



def main():

    filename, output_filename, duluth_only = get_commandline_args()

    hr_data = pd.read_csv(filename)
    hr_data = hr_data[hr_data['Empl Class'] == 'Graduate Assistants']

    hr_data['Department'] = hr_data['ZDeptID'].apply(get_text_after_dash)
    hr_data['Employer'] = hr_data['Department'].apply(get_first_word_in_text)
    hr_data['Job Code'] = hr_data['Job Code - Job Title'].apply(get_text_before_dash)
    hr_data['Job Title'] = hr_data['Job Code - Job Title'].apply(get_text_after_dash)

    if duluth_only:
        grad_is_in_duluth = hr_data['Employer'] == 'UMD'
        hr_data = hr_data[grad_is_in_duluth]

    hr_data.drop_duplicates(subset=['Emplid'], inplace=True)

    columns_to_drop = ['Day Date',
                       'Normalized Hourly Base Rate',
                       'Salary Grade',
                       'Minimum Hourly Rate',
                       'Midpoint Hourly Rate',
                       'Maximum Hourly Rate',
                       'Compa Ratio',
                       'Normalized Annual Base Salary',
                       'Calculated Annual P12',
                       'Calculated Annual P10',
                       'Calculated Annual P09',
                       'Employee Record Number',
                       'Job Code - Job Title',
                       'Job Code Start Date',
                       'Years in Job Code',
                       'University Start Date',
                       'Years at the University',
                       'Paygroup',
                       'Empl Class',
                       'Standard Hours',
                       'College/Admin Unit',
                       'ZDeptID']

    hr_data.drop(columns=columns_to_drop, inplace=True)

    hr_data.to_csv(output_filename, index=False)



if __name__ == '__main__':
    main()

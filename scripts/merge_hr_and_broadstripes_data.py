"""
Takes cleaned HR data, current Broadstripes data, and merges it.
The output is a list of people who are in current HR data and Broadstripes data, and a different list of people who are in HR data but not yet in Broadstripes.
"""
import argparse

import pandas as pd

def get_commandline_args():

    desc = 'Takes cleaned HR data, current Broadstripes data, and merges it.'
    parser = argparse.ArgumentParser(description=desc)

    parser.add_argument('--hr_filename', help='name of cleaned hr csv file')
    parser.add_argument('--broadstripes_filename', help='name of broadstripes csv file')
    parser.add_argument('--preexisting_people_filename', 
                        help='name of output file for people who are already in Broadstripes (must be csv)')
    parser.add_argument('--new_people_filename', 
                        help='name of output file for people who are not yet in Broadstripes (must be csv)')
    parser.add_argument('--current_bargaining_unit_code',
                        help='Name of checkbox in Broadstripes denoting current bargaining unit status (e.g. BUF23)')

    args = parser.parse_args()

    return (args.hr_filename, args.broadstripes_filename, 
            args.preexisting_people_filename, args.new_people_filename,
            args.current_bargaining_unit_code)



def main():
    
    (hr_filename, broadstripes_filename, 
     preexisting_people_filename, new_people_filename,
     current_bargaining_unit_code) = get_commandline_args()

    # hr_filename = "data/2025_05_12_HR_data_cleaned.csv"
    # broadstripes_filename = "data/2025_05_12_BS_data.csv"
    # preexisting_people_filename = "data/2025_05_12_preexisting_people.csv"
    # new_people_filename = "data/2025_05_12_new_people.csv"
    # current_bargaining_unit_code = "BUS25"

    hr_data = pd.read_csv(hr_filename)
    bs_data = pd.read_csv(broadstripes_filename)

    combined_data = pd.merge(hr_data, bs_data, 
                             left_on='Emplid', right_on='EMPLID', 
                             how='outer', indicator=True)

    old_columns_to_drop = ['First Name_y', 
                           'Last Name_y',
                           'Department_y',
                           'Employer_y']
    combined_data.drop(columns=old_columns_to_drop, inplace=True)

    new_columns_to_rename = {'First Name_x': 'First Name',
                             'Last Name_x': 'Last Name',
                             'Department_x': 'Department',
                             'Employer_x': 'Employer'}
    combined_data.rename(columns=new_columns_to_rename, inplace=True)

    superfluous_columns_to_drop = ['Middle Name',
                                   'Nickname',
                                   'Title',
                                   'Classification',
                                   'EMPLID',
                                   'Original Sort Order']
    combined_data.drop(columns=superfluous_columns_to_drop, inplace=True)

    combined_data[current_bargaining_unit_code] = 'Yes'

    old_people = combined_data[combined_data['_merge'] == 'both'].copy()
    new_people = combined_data[combined_data['_merge'] == 'left_only'].copy()

    old_people.drop(columns='_merge', inplace=True)
    new_people.drop(columns=['_merge', 'Broadstripes ID', 'UMN GLU_ID'], inplace=True)

    old_people.to_csv(preexisting_people_filename, index=False)
    new_people.to_csv(new_people_filename, index=False)



if __name__ == '__main__':
    main()

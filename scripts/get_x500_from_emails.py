"""
Given a column of umn emails in a spreadsheet, gets x500
"""
import argparse
import pandas as pd
import re

def get_commandline_args():

    description = 'Given a column of umn emails in a spreadsheet, gets x500.'
    parser = argparse.ArgumentParser(description=description)

    parser.add_argument('--filename', help='csv filename')
    parser.add_argument('--output_filename', help='output csv filename')
    parser.add_argument('--email_column', help='column holding email')
    parser.add_argument('--x500_column',
                        help='column to which x500 will be output')

    args = parser.parse_args()

    return args.filename, args.output_filename, args.email_column, args.x500_column

def main():

    filename, output_filename, email_column, x500_column = get_commandline_args()
    data = pd.read_csv(filename)

    pattern = '(.*)@(?:umn|d.umn|crk.umn|r.umn|morris.umn)\.edu$'
    apply_search = lambda x: re.search(pattern, x).groups(0)[0]
    data[x500_column] = data[email_column].apply(apply_search)

    data.to_csv(output_filename)

if __name__ == '__main__':

    main()

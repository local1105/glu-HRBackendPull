'''
Given a webpage url, a pattern to match (either html
pattern or a regex pattern), and an enrolled program string this script
finds the UMN emails therein and prints out a csv with the emails and
enrolled program data in columns. This spreadsheet can then be uploaded to
Broadstripes to populate enrolled program data.
'''

# Command for physics:
# python get_enrolled_program_data.py --url https://cse.umn.edu/physics/graduate-students --person_xpath "//*[contains(@class, 'person-info')]" --name_xpath ".//*[contains(@class, 'field--name-field-person-name')]" --email_xpath ".//*[contains(@class, 'field--name-field-person-email')]" --output_filename physics_department.csv --unparsed_filename unparsed.csv

# Command for math:
# python get_enrolled_program_data.py --url https://cse.umn.edu/math/graduate-students --person_xpath "//*[contains(@class, 'pl-col-two')]" --name_xpath ".//div[contains(@class, 'people-title')]/a" --email_xpath ".//*/div[contains(@class, 'people-email')]/a" --output_filename physics_department.csv --unparsed_filename unparsed.csv

# Command for statistics
# python get_enrolled_program_data.py --url https://cla.umn.edu/statistics/people/graduate-students --person_xpath "//*[contains(@class, 'field--name-body')]//li" --name_xpath ".//." --output_filename statistics_department.csv --unparsed_filename unparsed_statistics.csv

# Command for MICaB
# python get_enrolled_program_data.py --url https://med.umn.edu/micab/current-students/micab --person_xpath "//div[@class='accordion--wrapper ']" --name_xpath ".//div[contains(@class, 'field--name-field-heading')]" --email_xpath ".//*/p/span/a" --output_filename micab_department.csv --unparsed_filename unparsed_micab.csv

# TODO: 
# - Make it so data can easily be read into the people search scrape
# - For unresolved email, put in file that can be read into people search scrape
# - For unresolved name, just put email in the file
# - When Broadstripes does not already have people on file, run names through people search scrape first
# - Find guide on xpath notation (so other people can use this)

import argparse
import re

from selenium import webdriver
from selenium.webdriver.common.by import By

import pandas as pd

email_regex = r'(.*)@umn\.edu'

def get_commandline_args():

    description = '''Given a webpage url, a pattern to match (either html
    pattern or a regex pattern), and an enrolled program string this script
    finds the UMN emails therein and prints out a csv with the emails and
    enrolled program data in columns. This spreadsheet can then be uploaded to
    Broadstripes to populate enrolled program data.
    '''
    parser = argparse.ArgumentParser(description=description)

    parser.add_argument('--url', help='url of page to scrape')
    parser.add_argument('--person_xpath', 
                        help='xpath of element containing person')
    parser.add_argument('--name_xpath', 
                        help='xpath of element containing name')
    parser.add_argument('--email_xpath', 
                        help='xpath of element containing email')
    parser.add_argument('--output_filename',
                        help='name of the output csv file')
    parser.add_argument('--unparsed_filename',
                        help='name of the unparsed output csv file')

    args = parser.parse_args()

    return (args.url, args.person_xpath, args.name_xpath, 
            args.email_xpath, args.output_filename, args.unparsed_filename)



def setup_browser():

    opts = webdriver.FirefoxOptions()
    opts.set_preference("dom.disable_beforeunload", True)
    browser = webdriver.Firefox(options=opts)

    return browser



def main():
    
    (url, person_xpath, name_xpath, 
     email_xpath, output_filename, unparsed_filename) = get_commandline_args()

    browser = setup_browser()
    browser.get(url)
    person_elements = browser.find_elements(By.XPATH, person_xpath)

    names = []
    emails = []

    unparsed = []
    for person_element in person_elements:
        try:
            name = None
            if (name_xpath):
                name_element = person_element.find_element(By.XPATH, name_xpath)
                name = name_element.text

            email = None
            if (email_xpath):
                email_element = person_element.find_element(By.XPATH, email_xpath)
                print('email is:', email_element.text)
                match = re.search(email_regex, email_element.text)
                email = match.group(1)

            print('{}: {}@umn.edu'.format(name, email))
            names.append(name)
            emails.append(email)
        except Exception as e:
            print()
            print("Couldn't parse:")
            print('{}'.format(person_element.text))
            print()
            print(e)

            unparsed.append(person_element.text)

    browser.quit()

    data = pd.DataFrame({'name': names, 'UMN GLU_ID ID': emails})
    data.to_csv(output_filename, index=False)

    unparsed = pd.DataFrame({'unparsed': unparsed})
    unparsed.to_csv(unparsed_filename, index=False)
        

if __name__ == '__main__':
    main()

"""
Get People data from the UMN people search
Requires a valid UMN login (will be prompted to login at start)
Input must be a csv file with the following fields:
    - First Name
    - Last Name
    - Department
    - Broadstripes ID
Produces two files, the scraped data and the unresolved emails/names file
Note, since page loads could be slow, you may want a "large" Time to wait on each page

If you're trying to parse this script, start at the `main` function at the end.
"""

import argparse
import time
import datetime
import io
import os
import re

import pandas as pd

from selenium import webdriver
from selenium.webdriver.common import by
from selenium.common.exceptions import NoSuchElementException

DIRECTORY_TARGET = 'https://myaccount.umn.edu/lookup?SET_INSTITUTION=UMNTC&type=name&CN={}+{}&campus=a&role=sta'
INTERNET_ID_DIRECTORY_TARGET = 'https://myaccount.umn.edu/lookup?SET_INSTITUTION=UMNTC&type=Internet+ID&CN={}&campus=a&role=sta'

SINGLE_DATA_CONTAINER_LABEL = 'result__single-person'
MULTI_DATA_CONTAINER_LABEL = 'result__multi-person'

EMAIL_PATTERN = r'(.+)@(?:|d.|morris.)?umn.edu'

FINAL_DATA_FILE_NAME = '{}-umn-directory-data.csv'
UNRESOLVED_NAMES_FILE_NAME = '{}-unresolved-names.csv'



def get_commandline_args():
    
    desc = '''Get People data from the UMN people search
Requires a valid UMN login (will be prompted to login at start)
Input must be a csv file with the following fields:
    - First Name
    - Last Name
    - Broadstripes ID
Produces two files, the scraped data and the unresolved emails/names file
Note, since page loads could be slow, you may want a "large" Time to wait on each page
    '''
    parser = argparse.ArgumentParser(description=desc)

    parser.add_argument('--data_filename',
                        help=('csv file containing people to scrape.'
                              "Must include 'First Name', 'Last Name', and 'Broadstripes ID' fields"))
    parser.add_argument('--wait_time',
                        type=float,
                        help='Time to wait on each page in seconds')

    args = parser.parse_args()

    return (args.data_filename,args.wait_time)



def setup_browser():
    """
    Sets up selenium browser. Return is the browser object.
    """

    opts = webdriver.FirefoxOptions()
    opts.set_preference("dom.disable_beforeunload", True)
    browser = webdriver.Firefox(options=opts)

    return browser



def prompt_user_login(browser, n_names, wait_time):
    """
    Navigates to people search page so that user is prompted for their login.
    """

    # Navigate to the page (first time will require login, most likely)
    browser.get(DIRECTORY_TARGET.format('',''))
    
    input('Do UMN login, then press anykey to proceed...')
    
    input('{} Emails: Estimated Completion time: {} hour(s)... Press Any Key to proceed'.format(n_names, (
            wait_time * n_names) / 60 / 60))



def print_search_progress(full_name, name_index, n_names):
    
    search_update = '{}/{} - \n{}'.format(name_index, n_names - 1, full_name)
    print(search_update)



def find_person_on_page(browser):
    """
    Searches browser for HTML tags corresponding to people search results.
    Returns 'single_person' if the search returns one person, 'multi_person'
    if the search returns multiple people, and 'no_person' if the search comes
    up empty.
    """

    try:
        browser.find_element(by=by.By.CLASS_NAME, value=SINGLE_DATA_CONTAINER_LABEL)
        return 'single_person'
    except NoSuchElementException:
        pass
    
    try:
        browser.find_element(by=by.By.CLASS_NAME, value=MULTI_DATA_CONTAINER_LABEL)
        return 'multi_person'
    except NoSuchElementException:
        pass

    return 'no_person'



def get_single_person_from_multi(browser, name_row):
    """
    If the browser returns a multi-person match, this function uses the
    'Department' field from `name_row` to find which of the people in that
    match corresponds to the desired one. 
    It then searches that single person's x500 in the browser to return only
    a single match.
    """

    rawHTML = browser.page_source
    rawHTML = rawHTML.replace('<br>', '|')
    multi_frame = pd.read_html(io.StringIO(rawHTML))[0]
    x500 = get_x500_from_multi_person(multi_frame, name_row)
    browser.get(INTERNET_ID_DIRECTORY_TARGET.format(x500))

    return find_person_on_page(browser)
    


def get_person_data_from_html(browser):
    """
    People search outputs some html. 
    This functioon gets a properly-formatted data table from that.

    If you read straight from HTML, the data looks like the following table:

                     0                                                  1
    0     Appointment:  PhD Candidate Teaching Asst|CSENG Physics & As...
    1      Enrollment:             Science/Eng-TC|Twin Cities|Spring 2024
    2   Email Address:                                   myers716@umn.edu
    3     Internet ID:                                           myers716
    4  Office Address:  Physics And Astronomy|Room 130 TateH|0331A|116...
    5     Campus Mail:  Physics And Astronomy|Room 130 TateH|0331A (Ca...
    6    Office Phone:                                    +1 612-624-7375

    plus or minus certain entries. Hence, we have to use the first column as
    the new index, and the second column as the data.
    """

    raw_html = browser.page_source
    raw_html = raw_html.replace('<br>', '|')
    
    data = pd.read_html(io.StringIO(raw_html))[0]

    columns = list(data[0])
    list_data = list(data[1])
    
    return pd.DataFrame(columns=columns, data=[list_data])



def get_x500_from_multi_person(data_frame, name_row):
    """
    Given a DataFrame `data_frame` derived from a multi-person people search
    result, and a `name_row` frame which contains a person's department, this
    finds the person's x500 and searches it in the browser (so that there is
    only a single person returned).
    """

    split_department = lambda x: [string.strip() for string in x.split(';')]
    department_list = data_frame['Dept/College'].apply(split_department)

    department = name_row['Department']
    match_department = lambda x: department in x
    department_matches = department_list.apply(match_department)

    num_matches = department_matches.values.sum()

    if num_matches != 1:
        raise RuntimeError('Multi-person match has no department matches with searched person')

    email = data_frame[department_matches]['Email'].values[0]
    x500 = re.match(EMAIL_PATTERN, email).group(1)

    return x500



def get_x500(person_frame):
    """
    Given a DataFrame `person_frame` derived from the people search page, gets
    the x500 and returns it.
    """

    email = person_frame['Email Address:'][0]
    x500 = re.match(EMAIL_PATTERN, email).group(1)

    return x500



def get_enrollment_data(search_frame, person_frame):
    """
    Search output has `Enrollment` field, separated by a '|' character.
    This function splits that field into appropriate other fields based on the
    number of splits.
    These fields are `School Enrolled`, `Enrollment-Campus`, and `Enrollment-Semester`.
    """

    if not 'Enrollment:' in search_frame.columns:
        return person_frame
    
    enrollment_pieces = search_frame['Enrollment:'].values[0].split('|')
    
    if len(enrollment_pieces) >= 3:
        person_frame['School Enrolled'] = enrollment_pieces[0]
        person_frame['Enrollment-Campus'] = enrollment_pieces[1]
        person_frame['Enrollment-Semester'] = enrollment_pieces[2]
    else:
        person_frame['Enrollment-Campus'] = enrollment_pieces[0]
        person_frame['Enrollment-Semester'] = enrollment_pieces[1]
    
    return person_frame



def output_frame_to_csv(frame, filename):
    """
    Given a Pandas DataFrame `frame`, and a filename `filename` which has
    a single format field (i.e. contains '{}' as a placeholder for the date)
    this function outputs the `frame` as a csv.
    """

    current_time = datetime.datetime.now().strftime("%d-%m-%Y-%H-%M-%S")
    filename = os.path.join(os.getcwd(), filename.format(current_time))
    frame.to_csv(filename, index=False)



def main():

    data_filename, wait_time = get_commandline_args()

    names = pd.read_csv(data_filename)
    if len(names) <= 0:
        print('Input file does not contain any names!')
        return
    
    browser = setup_browser()
    prompt_user_login(browser, len(names), wait_time)
    
    # search each name
    unresolved_names = []
    final_data_collection = []
    for row_idx, name_row in names.iterrows():

        full_name = name_row['First Name'] + ' ' + name_row['Last Name']
        print_search_progress(name_row, row_idx, len(names))

        try:
            browser.get(DIRECTORY_TARGET.format(name_row['First Name'], name_row['Last Name']))
            time.sleep(wait_time)
    
            page_result = find_person_on_page(browser)
            if page_result == 'multi_person':
                page_result = get_single_person_from_multi(browser, name_row)
            if page_result == 'no_person':
                unresolved_names.append(full_name)
                continue

            search_frame = get_person_data_from_html(browser)

            person_frame = name_row.copy()
            person_frame['Email'] = search_frame['Email Address:'][0]
            person_frame['x500'] = get_x500(search_frame)
            person_frame = get_enrollment_data(search_frame, person_frame)

            final_data_collection.append(person_frame)
    
        except Exception as ex:
            print(ex)
            unresolved_names.append(full_name)
    
    browser.quit()
    
    final_data_collection = pd.concat(final_data_collection, axis=1).T
    output_frame_to_csv(final_data_collection, FINAL_DATA_FILE_NAME)
    
    if len(unresolved_names) > 0:
        unresolved_names = pd.DataFrame(columns=['Name'], data=unresolved_names)
        output_frame_to_csv(unresolved_names, UNRESOLVED_NAMES_FILE_NAME)
    
    print('Unresolved {}'.format(len(unresolved_names)))
    print('Data Collection Completed.')



if __name__ == '__main__':
    main()

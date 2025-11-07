"""
We did not start using employee IDs to uniquely mark grad workers until 
recently.
Hence, there are many (1,700) historical grad workers who do not have that
field.
We ran into a problem S24 wherein grad workers returned to the unit after a 
long hiatus, and the scheme of matching on Emplid did not work.
To rectify this, I'm going back and assigning all of them Emplid numbers.
That is this script.
"""

import argparse

import pandas as pd

def get_commandline_args():

    parser = argparse.ArgumentParser(description='match names for Emplid field')
    
    parser.add_argument('--historical_HR_data', 
                        help='csv containing historical HR data')
    parser.add_argument('--emplidless_data', 
                        help='csv containing stripes entries without emplid')

    args = parser.parse_args()

    return args.historical_HR_data, args.emplidless_data



# https://stackoverflow.com/a/54405767/7736506
def unique_cols(df):
    a = df.to_numpy() # df.values (pandas<0.24)
    return (a[0] == a).all(0)



def main():

    hr_filename, bs_filename = get_commandline_args()

    hr_data = pd.read_csv(hr_filename)
    bs_data = pd.read_csv(bs_filename, dtype={'EMPLID': 'Int64'})

    no_matches = []
    not_unique = []
    for idx, row in bs_data.iterrows():

        match_ar = ((hr_data['First Name'] == row['First Name']) 
                    & (hr_data['Last Name'] == row['Last Name']))

        # check for no matches
        if not (True in match_ar.value_counts().keys()):
            no_matches.append(row.copy())
            continue

        hr_matches = hr_data['Emplid'][match_ar]
        if not unique_cols(hr_matches):
            not_unique.append(row.copy())
            continue

        bs_data.at[idx, 'EMPLID'] = hr_matches.iloc[0]

    no_matches = pd.concat(no_matches, axis=1).T
    not_unique = pd.concat(not_unique, axis=1).T

    print(len(no_matches))
    print(len(not_unique))

    added_emplids = bs_data[bs_data['EMPLID'].notnull()]
    added_emplids.to_csv('added_emplid.csv')
    no_matches.to_csv('no_matches.csv')
    not_unique.to_csv('not_unique.csv')


if __name__ == '__main__':
    main()

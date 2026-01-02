"""
Extracts: Name, Phone Number, Email, Age (calculated from DOB)
For students with multiple phone numbers, creates separate rows.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import re

CURRENT_DATE = datetime(2025, 12, 29)
COLLEGE_ADDRESS = "Government Polytechnic Ghaziabad, Zafar Nagar, Meerut Road, Ghaziabad, Uttar Pradesh 201002 | https://maps.google.com/?q=28.6796,77.4433"

COURSE_MAP = {

    'INFORMATION TECH': 'Diploma',
    'ELECTRONICS': 'Diploma',
    'CIVIL': 'Diploma',
    'IDD': 'Diploma',
    'ME AUTO': 'Diploma',
    'ME PROD': 'Diploma',
    'ME CAD': 'Diploma',
    'PGDCHN': 'PGD',
    'MASSCOM': 'PGD',
    'PGDWD': 'PGD',

    'Form Responses 1': 'Diploma',
    'IT': 'Diploma',
    'Civil': 'Diploma',
    'Electronics': 'Diploma',
    'Automobile': 'Diploma',
    'cad': 'Diploma',
    'prod': 'Diploma',
    'wd': 'PGD',
    'masscom': 'PGD',
    'chn': 'PGD',
    'cyber': 'PGD',
    'iot': 'PGD'
}

BRANCH_MAP = {

    'INFORMATION TECH': 'Information Technology',
    'ELECTRONICS': 'Electronics Engineering',
    'CIVIL': 'Civil Engineering',
    'IDD': 'Interior Design & Decoration',
    'ME AUTO': 'Mechanical Engineering (Automobile)',
    'ME PROD': 'Mechanical Engineering (Production)',
    'ME CAD': 'Mechanical Engineering (CAD)',
    'PGDCHN': 'Computer Hardware & Networking',
    'MASSCOM': 'Mass Communication & Journalism',
    'PGDWD': 'Web Designing',

    'Form Responses 1': None,  
    'IT': 'Information Technology',
    'Civil': 'Civil Engineering',
    'Electronics': 'Electronics Engineering',
    'Automobile': 'Mechanical Engineering (Automobile)',
    'cad': 'Mechanical Engineering (CAD)',
    'prod': 'Mechanical Engineering (Production)',
    'wd': 'Web Designing',
    'masscom': 'Mass Communication & Journalism',
    'chn': 'Computer Hardware & Networking',
    'cyber': 'Cyber Security',
    'iot': 'IoT'
}

BRANCH_NORMALIZE = {

    'Civil Engg': 'Civil Engineering',
    'Civil': 'Civil Engineering',

    'Electronics': 'Electronics Engineering',

    'IT': 'Information Technology',
    'Information Tech': 'Information Technology',

    'ME CAD': 'Mechanical Engineering (CAD)',
    'Mechanical Engg CAD': 'Mechanical Engineering (CAD)',

    'ME Production': 'Mechanical Engineering (Production)',
    'ME Prod': 'Mechanical Engineering (Production)',
    'Mechanical Engg Production': 'Mechanical Engineering (Production)',

    'ME Automobile': 'Mechanical Engineering (Automobile)',
    'ME Auto': 'Mechanical Engineering (Automobile)',
    'Mechanical Engg Automobile': 'Mechanical Engineering (Automobile)',

    'IDD': 'Interior Design & Decoration',
    'Interior Design and Decoration': 'Interior Design & Decoration',

    'PGD in Computer Hardware & Networking': 'Computer Hardware & Networking',
    'PGDCHN': 'Computer Hardware & Networking',
    'chn': 'Computer Hardware & Networking',

    'PGD in Web Designing': 'Web Designing',
    'PGDWD': 'Web Designing',
    'wd': 'Web Designing',

    'PGD in Mass Communication & Journalism': 'Mass Communication & Journalism',
    'MASSCOM': 'Mass Communication & Journalism',
    'masscom': 'Mass Communication & Journalism',

    'PGD in Cyber Security': 'Cyber Security',
    'cyber': 'Cyber Security',

    'PGD in IoT': 'IoT',
    'iot': 'IoT'
}

def normalize_branch(branch):
    """Normalize branch name to standard representation"""
    if pd.isna(branch):
        return branch
    branch_str = str(branch).strip()
    return BRANCH_NORMALIZE.get(branch_str, branch_str)

def clean_enrollment_number(enrollment):
    """Clean and validate enrollment number for visualization"""
    if pd.isna(enrollment):
        return np.nan

    enroll_str = str(enrollment).strip()

    enroll_str = enroll_str.replace('-', '')

    if not enroll_str:
        return np.nan

    if len(enroll_str) == 10 and enroll_str.isdigit():
        return np.nan  

    if enroll_str.isdigit() and len(enroll_str) < 4:
        return np.nan

    if enroll_str.isdigit() and 13 <= len(enroll_str) <= 15:
        enroll_str = 'E' + enroll_str

    if enroll_str.startswith('E'):
        digits = enroll_str[1:]
        if digits.isdigit() and 12 <= len(digits) <= 16:
            return enroll_str

    return np.nan

def clean_percentage(value):
    """Clean and normalize percentage values to 0-100 range"""
    if pd.isna(value):
        return np.nan

    val_str = str(value).strip().upper()

    if val_str in ['NA', 'NO', '"NA"', 'CHN', 'N/A', '/NA', ' NA', 'NONE', '']:
        return np.nan

    val_str = val_str.replace('%', '').replace('℅', '').replace(',', '.').strip()

    import re
    match = re.search(r'(\d+\.?\d*)', val_str)
    if not match:
        return np.nan

    try:
        num = float(match.group(1))

        if num > 1900 and num < 2100:
            return np.nan

        if 0 < num <= 1:
            num = num * 100

        if 0 <= num <= 100:
            return round(num, 2)
        else:
            return np.nan
    except:
        return np.nan

def normalize_preference(value):
    """Normalize preference after graduation to standard categories"""
    if pd.isna(value):
        return np.nan

    val_str = str(value).strip().lower()

    if val_str in ['job', 'jobs']:
        return 'Job'
    elif val_str in ['btech', 'b.tech', 'b tech']:
        return 'Higher Studies (B.Tech)'
    elif val_str in ['higher studies', 'higher study', 'higherstudies']:
        return 'Higher Studies'
    elif val_str in ['preparation', 'govt job preparation', 'preparation for govt job', 'government job']:
        return 'Govt Job Preparation'
    elif val_str in ['self employment', 'self employed', 'selfemployment', 'business']:
        return 'Self Employment'
    else:
        return value.strip()  

def normalize_placement(value):
    """Normalize placement company names"""
    if pd.isna(value):
        return np.nan

    val_str = str(value).strip()

    if val_str.lower() in ['not interested', 'dropped', 'preparation', 'btech', 'b.tech', 'self employed']:
        return np.nan

    result = val_str.upper()

    replacements = {
        'DIXION': 'DIXON',
        'MINTERGRAPH': 'M INTERGRAPH',
        'MINTERGRAPH SYSTEMS P.LTD.': 'M INTERGRAPH',
        'MINTERGRAPH SYSTEMS PVT. LTD.': 'M INTERGRAPH',
        'M INTERGRAPH SYSTEMS P. LTD': 'M INTERGRAPH',
        'YAZAKI INDIA LTD': 'YAZAKI INDIA',
        'HERO MOTORS LTD': 'HERO MOTORS',
        'WIIPRO': 'WIPRO',
        'APESTERON P.LTD.': 'APESTERON',
        'APESTERON P. LTD.': 'APESTERON',
        'RACL GEARTECH LTD': 'RACL GEARTECH',
        'SRIRAM PISTONS': 'SRIRAM PISTONS',
        'SHRI CEMENTS LTD': 'SHRI CEMENTS',
        'URGENT IT SOLUTIONS': 'URGENT IT',
        'ITC LTD': 'ITC',
        'LAVA INT. PVT. LTD.': 'LAVA INTERNATIONAL',
        'LAVA INT. P.LTD': 'LAVA INTERNATIONAL',
        'HAVELLS LTD': 'HAVELLS',
        'JINDAL STAINLESS': 'JINDAL',
        'JINDAL STEEL': 'JINDAL',
        'JINDAL STEELS': 'JINDAL',
    }

    for old, new in replacements.items():
        result = result.replace(old, new)

    return result.strip()

def calculate_age(dob):
    """Calculate age from date of birth"""
    if pd.isna(dob):
        return np.nan
    try:
        if isinstance(dob, str):
            for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%d/%m/%Y', '%m/%d/%Y']:
                try:
                    dob = datetime.strptime(dob, fmt)
                    break
                except:
                    continue
        if isinstance(dob, datetime) or isinstance(dob, pd.Timestamp):
            age = CURRENT_DATE.year - dob.year - ((CURRENT_DATE.month, CURRENT_DATE.day) < (dob.month, dob.day))
            return age
    except:
        pass
    return np.nan

def clean_phone_number(phone):
    """Clean and format phone number, returns list of phone numbers"""
    if pd.isna(phone):
        return []
    phone_str = str(phone)

    if 'e' in phone_str.lower():
        try:
            phone = int(float(phone))
            phone_str = str(phone)
        except:
            pass

    phone_numbers = []
    parts = re.split(r'[/,\s]+', phone_str)

    for part in parts:
        digits = re.sub(r'\D', '', part)

        if len(digits) == 12 and digits.startswith('91'):
            digits = digits[2:]
        elif len(digits) == 11 and digits.startswith('0'):
            digits = digits[1:]

        if len(digits) == 10:
            phone_numbers.append(int(digits))

    return phone_numbers if phone_numbers else []

def process_raw_data_1():
    """Process raw_data_1.xlsx"""
    xlsx = pd.ExcelFile('raw_data_1.xlsx')
    all_data = []

    for sheet_name in xlsx.sheet_names:
        df = pd.read_excel(xlsx, sheet_name=sheet_name)
        course = COURSE_MAP.get(sheet_name, 'Diploma')
        branch = BRANCH_MAP.get(sheet_name, sheet_name)
        branch = normalize_branch(branch)  

        for _, row in df.iterrows():
            name = row.get('Name', np.nan)
            email = row.get('Email Address', np.nan)
            phone = row.get('Mobile Number', np.nan)
            dob = row.get('Date of Birth', np.nan)
            enrollment = clean_enrollment_number(row.get('Enrollment Number', np.nan))

            gender = row.get('Gender', np.nan)
            percent_10 = clean_percentage(row.get('% in 10', np.nan))
            percent_12 = clean_percentage(row.get('%in 12(Write "NA" if 12 not attended)', np.nan))
            percent_diploma = clean_percentage(row.get('Aggregate % in Diploma(up to 2nd semester(Masscomm)/4th semester(Rest all except CHN & WD); CHN & WD students write "NA")', np.nan))
            preference = normalize_preference(row.get('What would you prefer after passing out from GP Ghaziabad?', np.nan))
            placed_company = normalize_placement(row.get('PLACED @ COMPANY', np.nan))

            if pd.notna(gender):
                gender_str = str(gender).upper().strip()
                if gender_str in ['M', 'MALE', 'MALW', 'MAIL', 'M.']:
                    gender = 'Male'
                elif gender_str in ['F', 'FEMALE', 'FEMAL']:
                    gender = 'Female'
                else:
                    gender = np.nan 
            else:
                gender = np.nan

            if pd.isna(name):
                continue

            age = calculate_age(dob)
            phone_numbers = clean_phone_number(phone)

            if phone_numbers:
                for phone_num in phone_numbers:
                    all_data.append({
                        'Name': name,
                        'Phone Number': phone_num,
                        'Email': email,
                        'Age': age,
                        'Course': course,
                        'Branch': branch,
                        'Enrollment Number': enrollment,
                        'Gender': gender,
                        '% in 10th': percent_10,
                        '% in 12th': percent_12,
                        '% in Diploma': percent_diploma,
                        'Preference After Graduation': preference
                    })
            else:
                all_data.append({
                    'Name': name,
                    'Phone Number': np.nan,
                    'Email': email,
                    'Age': age,
                    'Course': course,
                    'Branch': branch,
                    'Enrollment Number': enrollment,
                    'Gender': gender,
                    '% in 10th': percent_10,
                    '% in 12th': percent_12,
                    '% in Diploma': percent_diploma,
                    'Preference After Graduation': preference
                })

    return all_data

def process_raw_data_2():
    """Process raw_data_2.xlsx"""
    xlsx = pd.ExcelFile('raw_data_2.xlsx')
    all_data = []

    for sheet_name in xlsx.sheet_names:
        df = pd.read_excel(xlsx, sheet_name=sheet_name)
        default_course = COURSE_MAP.get(sheet_name, 'Diploma')
        default_branch = BRANCH_MAP.get(sheet_name, sheet_name)

        for _, row in df.iterrows():
            name = row.get('Name', np.nan)
            email = row.get('Email Address', np.nan)
            phone = row.get('Mobile Number', np.nan)
            dob = row.get('Date  of Birth', row.get('Date of Birth', np.nan))

            branch_col = row.get('Branch', np.nan)
            if pd.notna(branch_col):
                branch = normalize_branch(str(branch_col))
            else:
                branch = normalize_branch(default_branch)

            course_col = row.get('Course', np.nan)
            if pd.notna(course_col):
                course = str(course_col)
            else:
                course = default_course

            enrollment = clean_enrollment_number(row.get('Enrollment Number', np.nan))

            percent_10 = clean_percentage(row.get('% in 10th', np.nan))
            percent_12 = clean_percentage(row.get('% in 12th (Write "NA" if 12 not done)', np.nan))
            percent_diploma = clean_percentage(row.get('Aggregate % in Diploma (up to 4th semester)', np.nan))
            preference = normalize_preference(row.get('After completing diploma what would you like to do', np.nan))

            if pd.isna(name):
                continue

            age = calculate_age(dob)
            phone_numbers = clean_phone_number(phone)

            if phone_numbers:
                for phone_num in phone_numbers:
                    all_data.append({
                        'Name': name,
                        'Phone Number': phone_num,
                        'Email': email,
                        'Age': age,
                        'Course': course,
                        'Branch': branch,
                        'Enrollment Number': enrollment,
                        'Gender': np.nan,  
                        '% in 10th': percent_10,
                        '% in 12th': percent_12,
                        '% in Diploma': percent_diploma,
                        'Preference After Graduation': preference
                    })
            else:
                all_data.append({
                    'Name': name,
                    'Phone Number': np.nan,
                    'Email': email,
                    'Age': age,
                    'Course': course,
                    'Branch': branch,
                    'Enrollment Number': enrollment,
                    'Gender': np.nan,
                    '% in 10th': percent_10,
                    '% in 12th': percent_12,
                    '% in Diploma': percent_diploma,
                    'Preference After Graduation': preference
                })

    return all_data

def main():
    print("Processing raw data files...")

    data1 = process_raw_data_1()
    data2 = process_raw_data_2()
    all_data = data1 + data2

    df = pd.DataFrame(all_data)

    person_data = {}
    for _, row in df.iterrows():
        name = row['Name']
        if name not in person_data:
            person_data[name] = {
                'phones': set(), 'email': None, 'age': None, 'course': None, 
                'branch': None, 'enrollment': None, 'gender': None,
                'percent_10': None, 'percent_12': None, 'percent_diploma': None,
                'preference': None
            }

        if pd.notna(row['Phone Number']):
            person_data[name]['phones'].add(row['Phone Number'])

        if person_data[name]['email'] is None and pd.notna(row['Email']):
            person_data[name]['email'] = row['Email']

        if person_data[name]['age'] is None and pd.notna(row['Age']):
            person_data[name]['age'] = row['Age']

        if person_data[name]['course'] is None and pd.notna(row['Course']):
            person_data[name]['course'] = row['Course']

        if person_data[name]['branch'] is None and pd.notna(row['Branch']):
            person_data[name]['branch'] = row['Branch']

        if person_data[name]['enrollment'] is None and pd.notna(row['Enrollment Number']):
            person_data[name]['enrollment'] = row['Enrollment Number']

        if person_data[name]['gender'] is None and pd.notna(row.get('Gender')):
            person_data[name]['gender'] = row['Gender']
        if person_data[name]['percent_10'] is None and pd.notna(row.get('% in 10th')):
            person_data[name]['percent_10'] = row['% in 10th']
        if person_data[name]['percent_12'] is None and pd.notna(row.get('% in 12th')):
            person_data[name]['percent_12'] = row['% in 12th']
        if person_data[name]['percent_diploma'] is None and pd.notna(row.get('% in Diploma')):
            person_data[name]['percent_diploma'] = row['% in Diploma']
        if person_data[name]['preference'] is None and pd.notna(row.get('Preference After Graduation')):
            person_data[name]['preference'] = row['Preference After Graduation']

    final_records = []
    for name, data in person_data.items():
        if data['phones']:
            for phone in data['phones']:
                final_records.append({
                    'Name': name,
                    'Phone Number': phone,
                    'Email': data['email'],
                    'Age': data['age'],
                    'College Address': COLLEGE_ADDRESS,
                    'Course': data['course'],
                    'Branch': data['branch'],
                    'Enrollment Number': data['enrollment'],
                    'Gender': data['gender'],
                    '% in 10th': data['percent_10'],
                    '% in 12th': data['percent_12'],
                    '% in Diploma': data['percent_diploma'],
                    'Preference After Graduation': data['preference'],
                    'Govt Polytechnic GHAZIABAD': 'Yes'
                })
        else:
            final_records.append({
                'Name': name,
                'Phone Number': np.nan,
                'Email': data['email'],
                'Age': data['age'],
                'College Address': COLLEGE_ADDRESS,
                'Course': data['course'],
                'Branch': data['branch'],
                'Enrollment Number': data['enrollment'],
                'Gender': data['gender'],
                '% in 10th': data['percent_10'],
                '% in 12th': data['percent_12'],
                '% in Diploma': data['percent_diploma'],
                'Preference After Graduation': data['preference'],
                'Govt Polytechnic GHAZIABAD': 'Yes'
            })

    df = pd.DataFrame(final_records)

    df = df.sort_values('Name').reset_index(drop=True)

    df.insert(0, 'S.No.', range(1, len(df) + 1))

    text_cols = ['Name', 'Phone Number', 'Email', 'College Address', 'Course', 'Branch', 
                 'Enrollment Number', 'Gender', 'Preference After Graduation', 'Govt Polytechnic GHAZIABAD']

    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].fillna('NA')

    output_excel = 'Processed_Data.xlsx'
    df.to_excel(output_excel, index=False, sheet_name='Processed Data')

    output_csv = 'Processed_Data_BI.csv'
    df.to_csv(output_csv, index=False, encoding='utf-8')

    print(f"\n=== Processing Complete ===")
    print(f"Total records: {len(df)}")
    print(f"Output saved to Excel: {output_excel}")
    print(f"Output saved to CSV: {output_csv}")
    print(f"\nRecords with Phone Number: {df['Phone Number'].notna().sum()}")
    print(f"Records with Email: {df['Email'].notna().sum()}")
    print(f"Records with Age: {df['Age'].notna().sum()}")
    print(f"Records with Course: {df['Course'].notna().sum()}")
    print(f"Records with Branch: {df['Branch'].notna().sum()}")

    phone_counts = df.groupby(['Name', 'Email']).size()
    multi_phone = phone_counts[phone_counts > 1]
    print(f"\nPersons with multiple phone numbers: {len(multi_phone)}")

    return df

if __name__ == "__main__":
    df = main()

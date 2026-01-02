# Student Data Insights Dashboard

This project is a data analysis and visualization tool I built to process student records from Government Polytechnic Ghaziabad. The goal is to take raw, messy spreadsheet data, clean it up automatically, and display the results in an easy-to-read interactive dashboard.

## Why I Built This

Handling raw data from forms and spreadsheets is often a mess—with typos, missing fields, and inconsistent formatting. I wanted to build a pipeline that handles all the tedious cleaning work (like standardizing branch names, fixing phone number formats, and deduplicating entries) so that administrators can focus on what the data is actually saying. 

The resulting Streamlit dashboard provides a clear picture of student demographics, academic trends, and career goals, making it easier to make data-driven decisions for the college.

## What It Does

*   **Data Cleaning Script**: Reads unstructured Excel files, normalizes text inputs, handles missing data, and outputs clean, standardized datasets.
*   **Interactive Dashboard**: A web application built with Streamlit that visualizes the cleaned data.
    *   **Demographics**: See the breakdown of students by age and gender.
    *   **Academic Performance**: Compare 10th grade, 12th grade, and Diploma scores across different branches.
    *   **Career Goals**: Track whether students want to pursue a job, higher studies, or government preparation based on their branch.

## Some Interesting Findings

During the analysis, I found a few notable trends in the data:
*   The student body is predominantly male (around 84%), which suggests there might be room for recruitment initiatives targeting female students in technical fields.
*   Students generally start with a solid academic foundation (averaging 74% in 10th grade), but their diploma performance varies significantly depending on their specific branch.
*   Career goals are highly dependent on the branch. For instance, mechanical and production students largely want to enter the workforce immediately, while electronics and civil engineering students are much more likely to pursue a B.Tech degree.

## Tech Stack

*   **Python**: Used for all the logic and scripting.
*   **Pandas & NumPy**: Handled the heavy lifting for data extraction and cleaning.
*   **Streamlit**: Used to quickly build and deploy the frontend dashboard.
*   **Plotly**: Powered all the interactive charts and graphs.

## How to Run the Project Locally

If you want to run this on your own machine, follow these steps:

1. Make sure you have Python installed.
2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Since the raw student data contains personal information, it isn't included in this repository. You'll need to place your own `raw_data_1.xlsx` and `raw_data_2.xlsx` files in the main folder.
4. Run the processing script to clean the data:
   ```bash
   python process_data.py
   ```
5. Start the dashboard:
   ```bash
   streamlit run dashboard.py
   ```



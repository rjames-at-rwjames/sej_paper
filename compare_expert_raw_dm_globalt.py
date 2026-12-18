# Script to read raw expert data from excel files
# and make error plots
# this time with raw data and the "decision-maker"
# now for global temperature figure for paper 
# including most up to date expert data
# updated to new data from Aug 26


# Import the required libraries
import os
import pandas as pd
from zipfile import BadZipFile
import re
import matplotlib.pyplot as plt
import numpy as np

# Directory containing the Excel files
raw_directory = './expert_data_raw_dec26'
dm_directory = './expert_results_dec26'
outdir = './figures/'
plotdir= outdir + 'expert_raw_dm_globalt/'

# Create the output directory if it doesn't exist
os.makedirs(plotdir, exist_ok=True)

# List to store the data from each raw file
data_frames = []

# Function to extract the numeric part from the filename for sorting
def extract_number(filename):
    match = re.search(r'(\d+)', filename)
    return int(match.group(1)) if match else float('inf')

# Get the list of filenames and sort them
filenames = sorted([f for f in os.listdir(raw_directory) if f.endswith('.xlsx')], key=extract_number)

# Read each Excel file and store the DataFrame in the list
for filename in filenames:
    if filename.endswith('.xlsx'):
        file_path = os.path.join(raw_directory, filename)
        try:
            df = pd.read_excel(file_path, engine='openpyxl')
            data_frames.append(df)
        except BadZipFile:
            print(f"Warning: {filename} is not a valid Excel file and will be skipped.")

# Check if there are any files read
if not data_frames:
    raise ValueError("No Excel files found in the directory")

# Number of rows in each file (excluding the header)
num_rows = len(data_frames[0])

# List to store the arrays for each row
# array for each question
arrays_evry_question = []

# Iterate over each row index (excluding the header)
for row_index in range(0, num_rows):
    question_data = []
    for df in data_frames:
        question_data.append(df.iloc[row_index].tolist())
    arrays_evry_question.append(question_data)

# Now list to store DM data from each file
dm_data_frames = []

# Get filename
dm_filename = 'SEJ_method_results_IW_all.xlsx'
dm_file_path = os.path.join(dm_directory, dm_filename)

try:
    df = pd.read_excel(dm_file_path, engine='openpyxl')
    dm_data_frames.append(df)
except BadZipFile:
    print(f"Warning: {filename} is not a valid Excel file and will be skipped.")

# Number of rows in each file (excluding the header)
num_rows_dm = len(dm_data_frames[0])

# List to store the arrays for each row
# array for each question
dm_arrays_evry_question = []

# Iterate over each row index (excluding the header)
for row_index in range(0, num_rows_dm):
    question_data = []
    for df in dm_data_frames:
        question_data.append(df.iloc[row_index].tolist())
    dm_arrays_evry_question.append(question_data)

# Loop to plot the data for each question
for i, qdata in enumerate(arrays_evry_question):

    # Get raw data for this question
    q_name= qdata[0][0].split('\t')[1]  # Extract QoI value

    if q_name != 'QoI2.3':
        continue

    fifth_percentiles = [data[3] for data in qdata]
    medians = [data[4] for data in qdata]
    ninety_fth_pciles = [data[5] for data in qdata]

    # Get values for error plots    
    lower_errors = [medians[i] - fifth_percentiles[i] for i in range(len(medians))]
    upper_errors = [ninety_fth_pciles[i] - medians[i] for i in range(len(medians))] 

    # Get dm data for question
    dm_qdata = None
    for data in dm_arrays_evry_question:
        if data[0][0].split('\t')[1] == q_name:
            dm_qdata = data
            break

    if qdata is None:
        print(f'Error: Data for question {q_name} not found')
        continue

    # Get expert data for this question
    dm_fifth_percentiles = [data[3] for data in dm_qdata]
    dm_medians = [data[4] for data in dm_qdata]
    dm_ninety_fth_pciles = [data[5] for data in dm_qdata]

    # Get values for error plots    
    dm_lower_errors = [dm_medians[i] - dm_fifth_percentiles[i] for i in range(len(dm_medians))]
    dm_upper_errors = [dm_ninety_fth_pciles[i] - dm_medians[i] for i in range(len(dm_medians))]

    # Plot the data
    plt.figure(figsize=(10, 7))
    plt.errorbar(medians, np.arange(1,(len(medians)+1)), xerr=[lower_errors, upper_errors], fmt='o', color='black', markersize=8, elinewidth=2.5)
    plt.errorbar(dm_medians, (len(medians)+1), xerr=[dm_lower_errors, dm_upper_errors], fmt='o', color='springgreen', markersize=8, elinewidth=2.5)
    plt.xlabel('Change in global mean temperature (°C)', fontsize=16)  
    plt.yticks(np.arange(1,23),list(range(1, len(medians) + 1)) + 
                   ['expert-pool'], fontsize=14)
    plt.savefig(plotdir + f'/question_{q_name}.png')
    plt.close()
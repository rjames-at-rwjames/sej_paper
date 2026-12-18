# Script to compare model data with expert - both dm and individuals
# multipanel for the three questions asked at interview
# temp mid century
# precip SON
# precip DJF
# using data from December 26

# Import the required libraries
import os
import pandas as pd
from zipfile import BadZipFile
import re
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

# Directory containing the Excel files
exp_directory_orig = './expert_data_raw_pre_int'
exp_directory_new = './expert_data_raw_dec26'
dm_directory = './expert_results_dec26'
mod_directory = '../sej_analysis/model_data'

outdir = './figures/'
plotdir= outdir + 'expert_model_comparison_raw_multiplot/'

# Figure details
figlabels=['a','b','c']
labpos=np.array([(0.02,0.98),(0.02,0.655),(0.02,0.33)])
order_by_median = True  # Set True to order experts (1-21) by median value (descending) in each panel
group_by_colour = True  # Set True to group experts by colour (interviewed at bottom, not interviewed above); can be combined with order_by_median

# Create the output directory if it doesn't exist
os.makedirs(plotdir, exist_ok=True)

# Function to extract the numeric part from the filename for sorting
def extract_number(filename):
    match = re.search(r'(\d+)', filename)
    return int(match.group(1)) if match else float('inf')

# Data on experts interviewed
interviewees = [1,2,8,12,14,15,17,18,21]
emailed = [19]
new_answers_for_precip = [2]
p_changed_answers_temp = [2,14,17]
p_changed_answers_son = [12,14,17]
p_changed_answers_djf = [1,12,18]

def get_colour_group(expert_id, variable):
    """Return sort rank for grouping experts by colour from bottom to top."""
    if expert_id in interviewees and expert_id not in new_answers_for_precip:
        return 0  # mediumblue: expert (interviewed)
    elif expert_id in new_answers_for_precip:
        return 1 if variable == 'precipitation' else 0  # limegreen (precip) / mediumblue (temp)
    elif expert_id in emailed:
        return 2  # green: expert (email)
    else:
        return 3  # dodgerblue: expert (no interview)


# Part 1a - Open the raw expert data - orig
#------------------------------------------
# List to store the data from each file
expert_data_frames = []

# Get the list of filenames and sort them
filenames = sorted([f for f in os.listdir(exp_directory_orig) if f.endswith('.xlsx')], key=extract_number)

# Read each Excel file and store the DataFrame in the list
for filename in filenames:
    if filename.endswith('.xlsx'):
        file_path = os.path.join(exp_directory_orig, filename)
        try:
            df = pd.read_excel(file_path, engine='openpyxl')
            expert_data_frames.append(df)
        except BadZipFile:
            print(f"Warning: {filename} is not a valid Excel file and will be skipped.")

# Check if there are any files read
if not expert_data_frames:
    raise ValueError("No Excel files found in the directory")

# Number of rows in each file (excluding the header)
num_rows_exp = len(expert_data_frames[0])

# List to store the arrays for each row
# array for each question
arrays_evry_question = []

# Iterate over each row index (excluding the header)
for row_index in range(0, num_rows_exp):
    question_data = []
    for df in expert_data_frames:
        question_data.append(df.iloc[row_index].tolist())
    arrays_evry_question.append(question_data)


# Part 1b - Open the raw expert data - new
#------------------------------------------
# List to store the data from each file
expert_data_frames_new = []

# Get the list of filenames and sort them
filenames = sorted([f for f in os.listdir(exp_directory_new) if f.endswith('.xlsx')], key=extract_number)

# Read each Excel file and store the DataFrame in the list
for filename in filenames:
    if filename.endswith('.xlsx'):
        file_path = os.path.join(exp_directory_new, filename)
        try:
            df = pd.read_excel(file_path, engine='openpyxl')
            expert_data_frames_new.append(df)
        except BadZipFile:
            print(f"Warning: {filename} is not a valid Excel file and will be skipped.")

# Check if there are any files read
if not expert_data_frames_new:
    raise ValueError("No Excel files found in the directory")

# Number of rows in each file (excluding the header)
num_rows_exp = len(expert_data_frames_new[0])

# List to store the arrays for each row
# array for each question
arrays_evry_question_new = []

# Iterate over each row index (excluding the header)
for row_index in range(0, num_rows_exp):
    question_data_new = []
    for df in expert_data_frames_new:
        question_data_new.append(df.iloc[row_index].tolist())
    arrays_evry_question_new.append(question_data_new)

# Part 1c - Open the dm expert data
#----------------------------------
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


# Part 2 - Start the plot
# -----------------------
g = plt.figure(figsize=(11,16))


# Part 3 - Start loop through questions
# -------------------------------------
# Loop to plot the data for each question
small_qs = ['1.8', '7.4', '6.9']
var = ['temperature', 'precipitation', 'precipitation']
xlabname = ['change in annual mean temperature (°C)', 'change in SON precipitation (%)', 'change in DJF precipitation (%)']
npanels = len(var)

for i in range(npanels):

    print(f'Running on '+ var[i])
    splot=i+1

    # Start subplot
    #--------------
    ax = plt.subplot(3,1,splot)

    this_question = small_qs[i]
    q_name = 'QoI' + this_question
    print(f'Getting data for question: {q_name}')

    # Get raw expert data for this question
    # -------------------------------------
    qdata_orig = None
    for data in arrays_evry_question:
        if data[0][0].split('\t')[1] == q_name:
            qdata_orig = data
            break

    if qdata_orig is None:
        print(f'Error: Data for question {q_name} not found')
        continue    

    qdata_new = None
    for data in arrays_evry_question_new:
        if data[0][0].split('\t')[1] == q_name:
            qdata_new = data
            break

    if qdata_new is None:
        print(f'Error: Data for question {q_name} not found')
        continue

    # Get dm data for question
    dm_qdata = None
    for data in dm_arrays_evry_question:
        if data[0][0].split('\t')[1] == q_name:
            dm_qdata = data
            break

    if dm_qdata is None:
        print(f'Error: Data for question {q_name} not found')
        continue


    # Open the model data for this question
    #--------------------------------------
    # Locate file
    model_file = os.path.join(mod_directory, f'Model_{q_name}.xlsx')

    # Check if file exists
    if os.path.exists(model_file):
        print(f'File found: {model_file}')

        # Read the Excel file into a DataFrame
        df = pd.read_excel(model_file, engine='openpyxl')

        # Initialize lists for names all values, or one ensmember per model
        cmip6_model_names = []
        cmip5_model_names = []
        cmip6_run_names = []
        cmip5_run_names = []

        # Process each row in the DataFrame to get model lists
        for index, row in df.iterrows():
            my_string = row[0]
            #print(my_string)
            parts = my_string.split("'")
            if len(parts) > 1:
                run_name = parts[1]
                model_name = parts[1].split()[0]
                ens_member = parts[1].split()[1]

                # Check if CMIP5 or CMIP6
                if len(ens_member) > 7:
                    cmip6_model_names.append(model_name)
                    cmip6_run_names.append(run_name)
                elif len(ens_member) < 8:
                    cmip5_model_names.append(model_name)
                    cmip5_run_names.append(run_name)
                else:
                    print('Error: ens_member length not 6 or more')
            else:
                print('Error: run name not found')

        # Remove duplicates from list of model names
        cmip6_model_names = list(dict.fromkeys(cmip6_model_names))
        cmip5_model_names = list(dict.fromkeys(cmip5_model_names))

        # Get counts
        nruns = len(df)
        ncmip6_mods = len(cmip6_model_names)
        ncmip5_mods = len(cmip5_model_names)
        ncmip6_runs = len(cmip6_run_names)
        ncmip5_runs = len(cmip5_run_names)

        # Print the total number of rows and number of models
        print(f'Total number of rows: {nruns}')
        print(f'Number of CMIP6 models: {ncmip6_mods}')
        print(f'Number of CMIP5 models: {ncmip5_mods}')
        print(f'Number of CMIP6 runs: {ncmip6_runs}')
        print(f'Number of CMIP5 runs: {ncmip5_runs}')

        # Initialize numpy arrays to collect data
        data_all_runs = np.zeros((nruns), dtype=float)
        data_all_cmip6 = np.zeros((ncmip6_runs), dtype=float)
        data_all_cmip5 = np.zeros((ncmip5_runs), dtype=float)
        data_cmip6_onerun = np.zeros((ncmip6_mods), dtype=float)
        data_cmip5_onerun = np.zeros((ncmip5_mods), dtype=float)

        # Initialize counters for each file
        all_cmip6_count = 0
        all_cmip5_count = 0
        cmip6_onerun_count = 0
        cmip5_onerun_count = 0

        # Start dummy list of model names
        model_names_dummy = []

        for index, row in df.iterrows():
            my_string = row[0]
            parts = my_string.split("'")
            if len(parts) > 1:
                run_name = parts[1]
                model_name = parts[1].split()[0]
                ens_member = parts[1].split()[1]

                # Check if this is first reference to that model
                first_member = model_name not in model_names_dummy

                # Append to dummy list of model names
                model_names_dummy.append(model_name)

                # Append to list of all values
                data_all_runs[index] = row[1]

                # Check if CMIP5 or CMIP6
                if len(ens_member) > 7:
                    data_all_cmip6[all_cmip6_count] = row[1]
                    all_cmip6_count += 1
                    if first_member:
                        data_cmip6_onerun[cmip6_onerun_count] = row[1]
                        cmip6_onerun_count += 1
                elif len(ens_member) < 8:
                    data_all_cmip5[all_cmip5_count] = row[1]
                    all_cmip5_count += 1
                    if first_member:
                        data_cmip5_onerun[cmip5_onerun_count] = row[1]
                        cmip5_onerun_count += 1
                else:
                    print('Error: ens_member length not 6 or more')
            else:
                print('Error: run name not found')


        # Get raw expert data for plot
        #-----------------------------
        fifth_percentiles = [data[3] for data in qdata_new]
        medians = [data[4] for data in qdata_new]
        ninety_fth_pciles = [data[5] for data in qdata_new]

        # Get values for error plots    
        lower_errors = [medians[i] - fifth_percentiles[i] for i in range(len(medians))]
        upper_errors = [ninety_fth_pciles[i] - medians[i] for i in range(len(medians))]

        # For question 1, remove outlier expert - if values higher than 10
        if q_name.split('.')[0] == 'QoI1':
            medians = [np.nan if m > 10 else m for m in medians]

        # Replace negative upper errors with NaN
        # for these experts only the median will be plotted
        #lower_errors = [np.nan if le < 0 else le for le in lower_errors]
        #upper_errors = [np.nan if ue < 0 else ue for ue in upper_errors]

        # Get orig expert data for plot 
        #---------------------------------
        fifth_percentiles_orig = [data[3] for data in qdata_orig]
        medians_orig = [data[4] for data in qdata_orig]
        ninety_fth_pciles_orig = [data[5] for data in qdata_orig]

        # Get values for error plots    
        lower_errors_orig = [medians_orig[i] - fifth_percentiles_orig[i] for i in range(len(medians_orig))]
        upper_errors_orig = [ninety_fth_pciles_orig[i] - medians_orig[i] for i in range(len(medians_orig))]

        # For question 1, remove outlier expert - if values higher than 10
        if q_name.split('.')[0] == 'QoI1':
            medians = [np.nan if m > 10 else m for m in medians]

        # Replace negative upper errors with NaN
        # for these experts only the median will be plotted
        #lower_errors = [np.nan if le < 0 else le for le in lower_errors]
        #upper_errors = [np.nan if ue < 0 else ue for ue in upper_errors]

        # Get dm data for plot
        #----------------------
        dm_fifth_percentiles = [data[3] for data in dm_qdata]
        dm_medians = [data[4] for data in dm_qdata]
        dm_ninety_fth_pciles = [data[5] for data in dm_qdata]

        # Get values for error plots    
        dm_lower_errors = [dm_medians[i] - dm_fifth_percentiles[i] for i in range(len(dm_medians))]
        dm_upper_errors = [dm_ninety_fth_pciles[i] - dm_medians[i] for i in range(len(dm_medians))]

        # Determine plotting order for experts (0-based indices)
        if group_by_colour and order_by_median:
            expert_order = sorted(
                range(len(medians)),
                key=lambda k: (
                    get_colour_group(k + 1, var[i]),
                    pd.isna(medians[k]),
                    -medians[k] if not pd.isna(medians[k]) else np.inf,
                    k,
                )
            )
        elif group_by_colour:
            expert_order = sorted(
                range(len(medians)),
                key=lambda k: (get_colour_group(k + 1, var[i]), k)
            )
        elif order_by_median:
            expert_order = sorted(
                range(len(medians)),
                key=lambda k: (pd.isna(medians[k]), -medians[k] if not pd.isna(medians[k]) else np.inf, k)
            )
        else:
            expert_order = list(range(len(medians)))

        # Map original expert ID (1-based) to plotted y-position (1-based)
        expert_ypos = {k + 1: pos + 1 for pos, k in enumerate(expert_order)}

        # Plot the expert data
        # -----------------------
        for pos, k in enumerate(expert_order):
            expert_id = k + 1
            y_pos = pos + 1
            if expert_id in interviewees and expert_id not in new_answers_for_precip:
                ax.errorbar(medians[k], y_pos, xerr=[[lower_errors[k]], [upper_errors[k]]], fmt='o', color='mediumblue', markersize=8, elinewidth=2.5)
            elif expert_id in emailed:
                ax.errorbar(medians[k], y_pos, xerr=[[lower_errors[k]], [upper_errors[k]]], fmt='o', color='green', markersize=8, elinewidth=2.5)
            elif expert_id in new_answers_for_precip:
                if var[i] == 'precipitation':
                    ax.errorbar(medians[k], y_pos, xerr=[[lower_errors[k]], [upper_errors[k]]], fmt='o', color='limegreen', markersize=8, elinewidth=2.5)
                elif var[i] == 'temperature':
                    ax.errorbar(medians[k], y_pos, xerr=[[lower_errors[k]], [upper_errors[k]]], fmt='o', color='mediumblue', markersize=8, elinewidth=2.5)
            else:
                ax.errorbar(medians[k], y_pos, xerr=[[lower_errors[k]], [upper_errors[k]]], fmt='o', color='dodgerblue', markersize=8, elinewidth=2.5)
        ax.errorbar(dm_medians, (len(medians)+1), xerr=[dm_lower_errors, dm_upper_errors], fmt='o', color='black', markersize=8, elinewidth=2.5)

        # plot extra error bar for those experts that changed answers
        if q_name.split('.')[0] == 'QoI1':
            changed_experts = p_changed_answers_temp
        elif q_name.split('.')[0] == 'QoI7':
            changed_experts = p_changed_answers_son
        elif q_name.split('.')[0] == 'QoI6':
            changed_experts = p_changed_answers_djf
        else:
            changed_experts = []

        if changed_experts:
            medians_changes = [medians_orig[exp_id - 1] for exp_id in changed_experts]
            lower_errors_changes = [lower_errors_orig[exp_id - 1] for exp_id in changed_experts]
            upper_errors_changes = [upper_errors_orig[exp_id - 1] for exp_id in changed_experts]
            y_changes = [expert_ypos[exp_id] - 0.4 for exp_id in changed_experts]
            ax.errorbar(medians_changes, y_changes, xerr=[lower_errors_changes, upper_errors_changes], fmt='o', color='grey', markersize=6, elinewidth=2)


        # Get data for error bars for model data
        cmods = [data_cmip6_onerun,  data_all_cmip6, data_cmip5_onerun, data_all_cmip5]
        cmod_name = ['CMIP6', 'CMIP6_all', 'CMIP5', 'CMIP5_all']
        for t in range(len(cmods)):

            ax.plot(cmods[t], [t+t+2+len(medians)]*len(cmods[t]), 'o', color='orangered', markersize=6, markerfacecolor='none', label=cmod_name[t])
   
            fifth_percentiles_cmod = np.percentile(cmods[t], 5)
            medians_cmod = np.median(cmods[t])
            ninety_fth_pciles_cmod = np.percentile(cmods[t], 95)

            lower_errors_cmod = [medians_cmod - fifth_percentiles_cmod]
            upper_errors_cmod = [ninety_fth_pciles_cmod - medians_cmod]

            _, caps, bars = ax.errorbar(medians_cmod, [t+t+3+len(medians)], xerr=[lower_errors_cmod, upper_errors_cmod],
                        fmt='o', color='orangered', markersize=8, elinewidth=2.5)
            for bar in bars:
                bar.set_linestyle('-')

        # Adjust y-axis to accommodate both error bars and boxplots
        plt.xlabel(xlabname[i], fontsize=13, labelpad=7)
        plt.xticks(fontsize=11)
        plt.yticks(np.arange(1, len(medians) + 10),
                   [k + 1 for k in expert_order] +
                   ['SEJ model',' ','CMIP6 1run', ' ','CMIP6 all', ' ', 'CMIP5 1run', ' ','CMIP5 all'], fontsize=10)
        if q_name == 'QoI1.8':
            plt.xlim(0,6)
        elif q_name == 'QoI7.4':
            plt.xlim(-80,160)
            plt.axvline(x=0, color='grey', linestyle='-', zorder=1)  # Add vertical line at zero on the x-axis
        elif q_name == 'QoI6.9':
            plt.xlim(-70,70)
            plt.axvline(x=0, color='grey', linestyle='-', zorder=1)  # Add vertical line at zero on the x-axis

# Adjust location of subplots and spacing
plt.subplots_adjust(left=0.13, right=0.69, top=0.98, bottom=0.06, wspace=0.2, hspace=0.2)

# Add legend to the right of all plots
legend_elements = [
    Line2D([0], [0], color='orangered', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='cmip'),
    Line2D([0], [0], color='green', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='expert (email)'),
    Line2D([0], [0], color='black', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='SEJ model'),
    Line2D([0], [0], color='limegreen', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='expert (new estimate)'),
    Line2D([0], [0], color='mediumblue', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='expert (interviewed)'),
    Line2D([0], [0], color='grey', marker='o', linestyle='-', linewidth=2,
        markersize=6, label='estimate pre interview'),
    Line2D([0], [0], color='dodgerblue', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='expert (no interview)'),
]

g.legend(handles=legend_elements, loc='center left',
           ncol=1, frameon=True, fancybox=True, facecolor='white', edgecolor='black',
           bbox_to_anchor=(0.71, 0.52),
           borderpad=0.7, fontsize=13, handlelength=2)


# Plot labels a to b
for lab in range(len(figlabels)):
    xloc=labpos[lab,0]
    yloc=labpos[lab,1]
    thislab=figlabels[lab]
    plt.figtext(xloc,yloc,thislab,fontsize=14,fontweight='bold')

suffix = ''
if group_by_colour:
    suffix += '_grouped'
if order_by_median:
    suffix += '_ordered'
outfile = f'compare_expert_model_raw_multipanel{suffix}.png'
plt.savefig(os.path.join(plotdir, outfile), dpi=300)
plt.close()
# Script to compare expert model and climate model range
# for regional temperature and regional precip
# temp - multi-scen
# precip - multi-seas
# using one run per model from CMIP6
# using updated data from December 26

# Import the required libraries
import os
import pandas as pd
from zipfile import BadZipFile
import re
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

# Directory containing the Excel files
exp_directory = './expert_results_dec26'
mod_directory = '../sej_analysis/model_data'

outdir = './figures/'
plotdir= outdir + 'expert_model_comparison_multipanel/'

# Figure details
figlabels=['a','b']
labpos=np.array([(0.03,0.965),(0.56,0.965)])

# Create the output directory if it doesn't exist
os.makedirs(plotdir, exist_ok=True)

# Part 1 - Open the expert data
#-------------------------------
# List to store the data from each file
expert_data_frames = []

# Get filename
filename = 'SEJ_method_results_IW_all.xlsx'
file_path = os.path.join(exp_directory, filename)

df = pd.read_excel(file_path, engine='openpyxl')
expert_data_frames.append(df)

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

# Part 2 - Start the plot
# -----------------------
g = plt.figure(figsize=(11,7))


# Part 3 - Start loop through temp or precip
# -------------------------------------------
# Loop to plot temperature or precipitation
var = ['temperature', 'precipitation']
xlabname = ['change in annual mean temperature (°C)', 'change in seasonal mean precipitation (%)']
npanels = len(var)

for i in range(npanels):

    print(f'Running on '+ var[i])
    splot=i+1

    # Start subplot
    #--------------
    ax = plt.subplot(1,2,splot)

    # Define details for the plotting order and labels
    if var[i] == 'temperature':
        nsmalls = 12
        small_qs = ['1.1', '1.4', '1.7', '3.1', '1.2', '1.5', '1.8', '3.2', '1.3', '1.6', '1.9', '3.3']
        y_num = [1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14]
        cols = ['mediumblue','fuchsia', 'r','springgreen','mediumblue','fuchsia', 'r','springgreen', 'mediumblue','fuchsia', 'r','springgreen']
        y_labels = ['ssp1-2.6', 'ssp2-4.5', 'ssp5-8.5', 'no_scen', '2020-2050', 'ssp1-2.6', 'ssp2-4.5', 'ssp5-8.5', 'no_scen', '2045-2075', 'ssp1-2.6', 'ssp2-4.5', 'ssp5-8.5', 'no_scen', '2070-2100']
    elif var[i] == 'precipitation':
        nsmalls = 8
        small_qs = ['7.5', '7.6', '6.8', '6.9', '7.3', '7.4', '7.1', '7.2']
        y_num = [1, 2, 4, 5, 7, 8, 10, 11]
        cols = ['r', 'r', 'r', 'r', 'r', 'r', 'r', 'r']
        y_labels = ['2045-2075','2070-2100','MAM','2045-2075','2070-2100','DJF','2045-2075','2070-2100','SON','2045-2075','2070-2100','JJA']

    # Part 4 - Loop through small questions
    #--------------------------------------
    for j in range(nsmalls):

        this_question = small_qs[j]
        q_name = 'QoI' + this_question
        print(f'Getting data for question: {q_name}')

        # Part 4a - Get expert data for that question and plot
        # ---------------------------------------------------
        qdata = None
        for data in arrays_evry_question:
            if data[0][0].split('\t')[1] == q_name:
                qdata = data
                break

        if qdata is None:
            print(f'Error: Data for question {q_name} not found')
            continue

        # Get expert data for this question
        fifth_percentiles = [data[3] for data in qdata]
        medians = [data[4] for data in qdata]
        ninety_fth_pciles = [data[5] for data in qdata]

        # Get values for error plots    
        lower_errors = [medians[i] - fifth_percentiles[i] for i in range(len(medians))]
        upper_errors = [ninety_fth_pciles[i] - medians[i] for i in range(len(medians))]

        # Plot error bars for expert data
        ax.errorbar(medians, [y_num[j]], xerr=[lower_errors, upper_errors],
                      fmt='o', color=cols[j], markersize=8, elinewidth=2.5)

        # Part 4b - Open the model data for that question and plot
        #---------------------------------------------------------
        if not q_name.startswith('QoI3'):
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

            # Get data for error bars for model data
            fifth_percentiles_cmip6 = np.percentile(data_cmip6_onerun, 5)
            medians_cmip6 = np.median(data_cmip6_onerun)
            ninety_fth_pciles_cmip6 = np.percentile(data_cmip6_onerun, 95)

            lower_errors_cmip6 = [medians_cmip6 - fifth_percentiles_cmip6]
            upper_errors_cmip6 = [ninety_fth_pciles_cmip6 - medians_cmip6]

            _, caps, bars = ax.errorbar(medians_cmip6, [y_num[j]+0.5], xerr=[lower_errors_cmip6, upper_errors_cmip6],
                      fmt='D', color=cols[j], markersize=8, elinewidth=2.5)
            for bar in bars:
                bar.set_linestyle('--')



    # finalise subplot
    plt.xlabel(xlabname[i], fontsize=13, labelpad=15)
    plt.xticks(fontsize=11)
    plt.yticks(np.arange(1, len(y_labels) + 1), y_labels, fontsize=12)
    plt.ylim(0, len(y_labels) + 1)  # Adjust ylim to fit all labels
    if var[i] == 'temperature':
        plt.xlim(0, 7)
        plt.ylim(0, 15)
        for tick_label in ax.get_yticklabels():
            if tick_label.get_text() in ['2020-2050', '2045-2075', '2070-2100']:
                tick_label.set_fontweight('bold')
    elif var[i] == 'precipitation':
        plt.axvline(x=0, color='grey', linestyle='-', zorder=1)  # Add vertical line at zero on the x-axis
        plt.ylim(0, 12)
        for tick_label in ax.get_yticklabels():
            if tick_label.get_text() in ['MAM', 'DJF', 'SON', 'JJA']:
                tick_label.set_fontweight('bold')



# Adjust location of subplots and spacing
plt.subplots_adjust(left=0.1, right=0.98, top=0.90, bottom=0.25, wspace=0.4, hspace=0.4)

# Add legend at bottom of all plots
legend_elements = [
    Line2D([0], [0], color='mediumblue', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='exp ssp1-2.6'),
    Line2D([0], [0], color='mediumblue', marker='D', linestyle='--', linewidth=2.5,
        markersize=8, label='cmip6 ssp1-2.6'),
    Line2D([0], [0], color='fuchsia', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='exp ssp2-4.5'),
    Line2D([0], [0], color='fuchsia', marker='D', linestyle='--', linewidth=2.5,
        markersize=8, label='cmip6 ssp2-4.5'),
    Line2D([0], [0], color='r', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='exp ssp5-8.5'),
    Line2D([0], [0], color='r', marker='D', linestyle='--', linewidth=2.5,
        markersize=8, label='cmip6 ssp5-8.5'),
    Line2D([0], [0], color='springgreen', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='exp no scenario'),
]

g.legend(handles=legend_elements, loc='lower center',
           ncol=4, frameon=True, fancybox=True, facecolor='white', edgecolor='black', bbox_to_anchor=(0.5, 0.02),
           borderpad=0.7, fontsize=13, handlelength=4)

# Plot labels a to b
for lab in range(len(figlabels)):
    xloc=labpos[lab,0]
    yloc=labpos[lab,1]
    thislab=figlabels[lab]
    plt.figtext(xloc,yloc,thislab,fontsize=14,fontweight='bold')


plt.savefig(plotdir + f'/compare_expert_model_multipanel.png', dpi=300)
plt.close()
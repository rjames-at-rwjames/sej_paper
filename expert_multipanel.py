# Script to plot expert decision makers 
# using results from sej method
# multi-panel plot
# a - for regional temperature diff scenarios i.e QoI1
# b - temperature different places 
# c - regional precipitation different seasons
# d - precipitation different places
# e - days over 35 degrees
# f - change in number of events  
# Uses latest results - December 2026 
# Uses "Item Weights"
# For subplot b uses the "noexp5" results, i.e. without expert 5 included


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

outdir = './figures/'
plotdir= outdir + 'expert_multipanel/'

# Create the output directory if it doesn't exist
os.makedirs(plotdir, exist_ok=True)

# Figure details
figlabels=['a','b','c','d', 'e', 'f']
labpos=np.array([(0.03,0.965),(0.56,0.965),(0.03,0.66),(0.56,0.66),(0.03,0.34),(0.56,0.34)])


# Part 1 - Open the expert data - normal
#--------------------------------------
# List to store the data from each file
expert_data_frames = []

# Get filename
filename = 'SEJ_method_results_IW_all.xlsx'
file_path = os.path.join(exp_directory, filename)

df = pd.read_excel(file_path, engine='openpyxl')
expert_data_frames.append(df)

# Number of rows in each file (excluding the header) - 99 rows 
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


# Part 1b - Open the expert data - noexp5
#--------------------------------------
# List to store the data from each file
expert_data_frames_noexp5 = []

# Get filename
filename = 'SEJ_method_results_IW_noexp5.xlsx'
file_path = os.path.join(exp_directory, filename)

df = pd.read_excel(file_path, engine='openpyxl')
expert_data_frames_noexp5.append(df)

# Number of rows in each file (excluding the header) - 99 rows 
num_rows_exp = len(expert_data_frames_noexp5[0])

# List to store the arrays for each row
# array for each question
arrays_evry_question_noexp5 = []

# Iterate over each row index (excluding the header)
for row_index in range(0, num_rows_exp):
    question_data = []
    for df in expert_data_frames_noexp5:
        question_data.append(df.iloc[row_index].tolist())
    arrays_evry_question_noexp5.append(question_data)



# Part 2 - Start the plot
# -----------------------
g = plt.figure(figsize=(10,14))


# Part a - Create subplot with 3 rows and 2 columns, and select the first subplot
#--------------------------------------------------------------------------------
# regional temp, diff scenarios 
ax = plt.subplot(3,2,1)

# Get variable details
var = ['temperature']
seas = ['annual']
big_qs=[1]
i=0

print(f'Running on '+ var[i])

nsmalls = 12
small_qs = ['1.1', '1.4', '1.7', '3.1', '1.2', '1.5', '1.8', '3.2', '1.3', '1.6', '1.9', '3.3']
y_num = [1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14]
cols = ['mediumblue','fuchsia', 'r','springgreen','mediumblue','fuchsia', 'r','springgreen', 'mediumblue','fuchsia', 'r','springgreen']
y_labels = ['ssp1-2.6', 'ssp2-4.5', 'ssp5-8.5', 'no_scen', '2020-2050', 'ssp1-2.6', 'ssp2-4.5', 'ssp5-8.5', 'no_scen', '2045-2075', 'ssp1-2.6', 'ssp2-4.5', 'ssp5-8.5', 'no_scen', '2070-2100']

# Loop through small questions
#------------------------------
for j in range(nsmalls):

    this_question = small_qs[j]
    q_name = 'QoI' + this_question
    print(f'Getting data for question: {q_name}')

    # Get expert data for that question and plot
    # ------------------------------------------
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
        
# Finalise the subplot
plt.xlabel('change in annual mean temperature (°C)', fontsize=13, labelpad=15)
ax.set_xlim(0,7)
plt.xticks(fontsize=12)
ax.set_yticks(np.arange(1, len(y_labels) + 1), y_labels, fontsize=12)
for tick_label in ax.get_yticklabels():
    if tick_label.get_text() in ['2020-2050', '2045-2075', '2070-2100']:
        tick_label.set_fontweight('bold')
ax.set_ylim(0, 15 + 1)  # Adjust ylim

# Part b - Select the second subplot
#------------------------------------
# temp for places 
ax = plt.subplot(3,2,2)

# Get variable details and collect data for plotting
nplaces=14
medians_all = np.zeros(shape=(nplaces))
lower_errors_all = np.zeros(shape=(nplaces))
upper_errors_all = np.zeros(shape=(nplaces))
place_names = []
y_num = np.arange(1, nplaces + 1)  # y positions for plotting
cnt=0

var = ['temperature', 'temperature']
seas = ['annual', 'annual']
places = ['countries','cities'] 
big_qs=[4, 5]
nbigs = len(big_qs)

for i in range(nbigs):

    print(f'Running on '+ var[i]+' and question '+str(big_qs[i]))

    # Define details for each big q 
    if big_qs[i] == 4 or big_qs[i] == 8:
        nsmalls = 7
        y_labels = ['Zimbabwe', 'Mozambique', 'South Africa', 'Malawi', 'Zambia', 'Madagascar', 'Eswatini']
    elif big_qs[i] == 5:
        nsmalls = 7
        y_labels = ['Lusaka', 'Antananarivo', 'Johannesburg', 'Harare', 'Cape Town', 'Lilongwe', 'Maputo']

    # Loop through small questions
    #------------------------------
    for j in range(nsmalls):

        this_question = str(big_qs[i]) + '.' + str(j+1)
        q_name = 'QoI' + this_question
        print(f'Getting data for question: {q_name}')

        # Part 4a - Get expert data for that question and plot
        # ------------------------------------------
        qdata = None
        for data in arrays_evry_question_noexp5:
            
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

        # Collect values into arrays
        medians_all[cnt] = medians[0]
        lower_errors_all[cnt] = lower_errors[0]
        upper_errors_all[cnt] = upper_errors[0]
        place_names.append(y_labels[j])
        cnt+=1   

# Now sort all collected values
sorted_indices = np.argsort(medians_all)
medians_all = np.array(medians_all)[sorted_indices]
lower_errors_all = np.array(lower_errors_all)[sorted_indices]
upper_errors_all = np.array(upper_errors_all)[sorted_indices]
place_names = np.array(place_names)[sorted_indices]

# Loop through small questions again to plot
for j in range(nplaces):
    median = [medians_all[j]]
    lower_error = [lower_errors_all[j]]
    upper_error = [upper_errors_all[j]]
    y_label = place_names[j]

    # Plot error bars for expert data
    plt.errorbar(median, [y_num[j]], xerr=[lower_error, upper_error], fmt='o', color='fuchsia',
                     markersize=8, elinewidth=2.5)

plt.xlabel('change in annual mean temperature (°C)', fontsize=13, labelpad=15)
plt.xticks(fontsize=12)
ax.set_yticks(np.arange(1, len(place_names) + 1), place_names, fontsize=12)
ax.set_ylim(0, nplaces+1)

# Part c - Select the third subplot
#-----------------------------------
# precip for seasons
ax = plt.subplot(3,2,3)

var = ['precipitation']
i=0

print(f'Running on '+ var[i])

# Define details for the plotting order and labels
nsmalls = 8
small_qs = ['7.5', '7.6', '6.8', '6.9', '7.3', '7.4', '7.1', '7.2']
y_num = [1, 2, 4, 5, 7, 8, 10, 11]
cols = ['r', 'r', 'r', 'r', 'r', 'r', 'r', 'r']
y_labels = ['2045-2075','2070-2100','MAM','2045-2075','2070-2100','DJF','2045-2075','2070-2100','SON','2045-2075','2070-2100', 'JJA']

# Loop through small questions
#------------------------------
for j in range(nsmalls):

    this_question = small_qs[j]
    q_name = 'QoI' + this_question
    print(f'Getting data for question: {q_name}')

    # Get expert data for that question and plot
    # ------------------------------------------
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
    ax.errorbar(medians, [y_num[j]], xerr=[lower_errors, upper_errors], fmt='o', markersize=8, elinewidth=2.5, color=cols[j])

# Finalise part c    
ax.axvline(x=0, color='grey', linestyle='-', zorder=1)  # Add vertical line at zero on the x-axis
plt.xlabel('change in seasonal mean precipitation (%)', fontsize=13, labelpad=15)
ax.set_yticks(np.arange(1, len(y_labels) + 1), y_labels, fontsize=12)
for tick_label in ax.get_yticklabels():
    if tick_label.get_text() in ['MAM', 'DJF', 'SON', 'JJA']:
        tick_label.set_fontweight('bold')
ax.set_ylim(0, 12)
plt.xticks(fontsize=12)

# Part d - Select the fourth subplot
#------------------------------------
# precip for countries
ax = plt.subplot(3,2,4)

# Get variable details
var = ['precipitation']
seas = ['DJF']
places = ['countries'] 
big_qs=[8]
i=0

print(f'Running on '+ var[i]+' and question '+str(big_qs[i]))

# Define details for the plotting order and labels
nsmalls = 7
cols = ['fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia']
y_labels = ['Zimbabwe', 'Mozambique', 'South Africa', 'Malawi', 'Zambia', 'Madagascar', 'Eswatini']
y_num = [1, 2, 3, 4, 5, 6, 7]

# Collect values for plotting
#-----------------------------
medians_all = np.zeros(shape=(nsmalls))
lower_errors_all = np.zeros(shape=(nsmalls))
upper_errors_all = np.zeros(shape=(nsmalls))

# Loop through small questions
#-------------------------------
for j in range(nsmalls):

    this_question = str(big_qs[i]) + '.' + str(j+1)
    q_name = 'QoI' + this_question
    print(f'Getting data for question: {q_name}')

    # Get expert data for that question and plot
    # ------------------------------------------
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

    # Collect values into arrays
    medians_all[j] = medians[0]
    lower_errors_all[j] = lower_errors[0]
    upper_errors_all[j] = upper_errors[0]   


# Now sort all collected values
sorted_indices = np.argsort(medians_all)
medians_all = np.array(medians_all)[sorted_indices]
lower_errors_all = np.array(lower_errors_all)[sorted_indices]
upper_errors_all = np.array(upper_errors_all)[sorted_indices]
y_labels = np.array(y_labels)[sorted_indices]

# Loop through small questions again to plot
#-------------------------------------------
for j in range(nsmalls):

    median = [medians_all[j]]
    lower_error = [lower_errors_all[j]]
    upper_error = [upper_errors_all[j]]
    y_label = y_labels[j]  
    
    # Plot error bar
    ax.errorbar(median, [y_num[j]], xerr=[lower_error, upper_error], fmt='o', markersize=8, elinewidth=2.5,  color=cols[j])

ax.axvline(x=0, color='grey', linestyle='-', zorder=1)  # Add vertical line at zero on the x-axis
plt.xlabel('change in DJF mean precipitation (%)', fontsize=13, labelpad=15)
ax.set_yticks(np.arange(1, len(y_labels) + 1), y_labels,fontsize=12)
ax.set_ylim(-1, 9)
ax.tick_params(axis='x', labelsize=12)

# Part e - Select the fifth subplot
#-----------------------------------
# days over 35
ax = plt.subplot(3,2,5)

# Get variable details
var = ['hot_days']
seas = ['annual']
places = ['cities'] 
big_qs=[9]
i=0

print(f'Running on '+ var[i]+' and question '+str(big_qs[i]))

# Define details for the plotting order and labels
if big_qs[i] == 9:
    print(f'Getting deets for cities question '+str(big_qs[i]))
    cols = ['fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia']
    y_labels = ['Lusaka', 'Antananarivo', 'Johannesburg', 'Harare', 'Cape Town', 'Lilongwe', 'Maputo']
    y_num = [1, 2, 3, 4, 5, 6, 7]
    nsmalls = len (y_num)
    print(y_labels)

# Collect values for plotting
#-----------------------------
medians_all = np.zeros(shape=(nsmalls))
lower_errors_all = np.zeros(shape=(nsmalls))
upper_errors_all = np.zeros(shape=(nsmalls))

# Loop through small questions
#------------------------------
for j in range(nsmalls):

    this_question = str(big_qs[i]) + '.' + str(y_num[j])
    q_name = 'QoI' + this_question
    print(f'Getting data for question: {q_name}')

    # Get expert data for that question and plot
    # -----------------------------------------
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

    # Collect values into arrays
    medians_all[j] = medians[0]
    lower_errors_all[j] = lower_errors[0]
    upper_errors_all[j] = upper_errors[0]   

# Now sort all collected values
sorted_indices = np.argsort(medians_all)
medians_all = np.array(medians_all)[sorted_indices]
lower_errors_all = np.array(lower_errors_all)[sorted_indices]
upper_errors_all = np.array(upper_errors_all)[sorted_indices]
y_labels = np.array(y_labels)[sorted_indices]

# Loop through small questions again to plot
#-------------------------------------------
for j in range(nsmalls):

    median = [medians_all[j]]
    lower_error = [lower_errors_all[j]]
    upper_error = [upper_errors_all[j]]
    y_label = y_labels[j]  
    
    # Plot error bar
    ax.errorbar(median, [y_num[j]], xerr=[lower_error, upper_error], fmt='o', markersize=8, elinewidth=2.5,  color=cols[j])

    
plt.xticks(fontsize=12)
plt.xlabel('days over 35°C per year', fontsize=12, labelpad=15)
plt.xlim(0,75)
plt.yticks(np.arange(1, len(y_labels) + 1), y_labels, fontsize=12)
plt.ylim(-1, 9)

# Part f - Select the sixth subplot
#----------------------------------
# diff precip events
ax = plt.subplot(3,2,6)

# Get variable details
var = ['precipitation']
i=0

print(f'Running on '+ var[i])

# Define details for the plotting order and labels
if var[i] == 'precipitation':
    small_qs = ['12.2', '12.4', '12.1',  '12.3', '11.3', '10.3']
    nsmalls= len(small_qs)
    y_num = [1, 2, 3, 4, 5, 6]
    cols = ['fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia']
    y_labels = ['COLs, S Africa', 'TTTs', 
                'TCs Cat 3+', 'TLs, Angola','Dry days, Jburg','V wet days, Jburg']

# Collect values for plotting
#-----------------------------
medians_all = np.zeros(shape=(nsmalls))
lower_errors_all = np.zeros(shape=(nsmalls))
upper_errors_all = np.zeros(shape=(nsmalls))

# Loop through small questions
#-----------------------------
for j in range(nsmalls):

    this_question = small_qs[j]
    q_name = 'QoI' + this_question
    print(f'Getting data for question: {q_name}')

    # Get expert data for that question and plot
    # ------------------------------------------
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

    # Collect values into arrays
    medians_all[j] = medians[0]
    lower_errors_all[j] = lower_errors[0]
    upper_errors_all[j] = upper_errors[0]   

# Now sort all collected values
sorted_indices = np.argsort(medians_all)
medians_all = np.array(medians_all)[sorted_indices]
lower_errors_all = np.array(lower_errors_all)[sorted_indices]
upper_errors_all = np.array(upper_errors_all)[sorted_indices]
y_labels = np.array(y_labels)[sorted_indices]

# Loop through small questions again to plot
#-------------------------------------------
for j in range(nsmalls):

    median = [medians_all[j]]
    lower_error = [lower_errors_all[j]]
    upper_error = [upper_errors_all[j]]
    y_label = y_labels[j]  
    
    # Plot error bar
    ax.errorbar(median, [y_num[j]], xerr=[lower_error, upper_error], fmt='o', markersize=8, elinewidth=2.5,  color=cols[j])

# Finalise part f 
plt.axvline(x=0, color='grey', linestyle='-', zorder=1)  # Add vertical line at zero on the x-axis
plt.xlabel('change in number of events (%)', fontsize=13, labelpad=15)
plt.xticks(fontsize=12)
plt.yticks(np.arange(1, len(y_labels) + 1), y_labels, fontsize=12)
plt.ylim(-1,8)


# Adjust location of subplots and spacing
plt.subplots_adjust(left=0.13, right=0.97, top=0.95, bottom=0.12, wspace=0.6, hspace=0.4)

# Add legend at bottom of all plots
legend_elements = [
    Line2D([0], [0], color='mediumblue', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='ssp1-2.6'),
    Line2D([0], [0], color='fuchsia', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='ssp2-4.5'),
    Line2D([0], [0], color='r', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='ssp5-8.5'),
    Line2D([0], [0], color='springgreen', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='no scenario'),
]

g.legend(handles=legend_elements, loc='lower center',
           ncol=4, frameon=True, fancybox=True, facecolor='white', edgecolor='black', bbox_to_anchor=(0.5, 0.01),
           borderpad=0.7, fontsize=14)

# Plot labels a to f
for lab in range(len(figlabels)):
    xloc=labpos[lab,0]
    yloc=labpos[lab,1]
    thislab=figlabels[lab]
    plt.figtext(xloc,yloc,thislab,fontsize=14,fontweight='bold')

plt.savefig(plotdir + f'/expert_multipanel.png', dpi=300)

plt.close()
# Script to plot expert decision makers 
# using results from sej method
# multi-panel plot
# supplementary figure
# a - for heavy rain days - cities
# b - for dry days - cities 
# c - for events - change in intensity
# d - for frequency of strong heat stress
# e - for years out of 20 with water shortages 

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
plotdir= outdir + 'expert_multipanel_supp/'

# Create the output directory if it doesn't exist
os.makedirs(plotdir, exist_ok=True)

# Figure details
figlabels=['a','b','c','d', 'e']
labpos=np.array([(0.03,0.965),(0.56,0.965),(0.03,0.65),(0.56,0.65),(0.03,0.34)])


# Part 1 - Open the expert data
#-------------------------------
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


# Part 2 - Start the plot
# -----------------------
g = plt.figure(figsize=(10,14))


# Part a - Create subplot with 3 rows and 2 columns, and select the first subplot
#--------------------------------------------------------------------------------
# heavy rainfall, diff cities 
ax = plt.subplot(3,2,1)

# Get variable details and collect data for plotting
var = ['precipitation']
seas = ['annual']
big_qs=[10]
i=0
nsmalls = 7
nplaces = nsmalls
medians_all = np.zeros(shape=(nplaces))
lower_errors_all = np.zeros(shape=(nplaces))
upper_errors_all = np.zeros(shape=(nplaces))
place_names = []
y_num = np.arange(1, nplaces + 1)  # y positions for plotting
cnt=0

print(f'Running on '+ var[i])

y_labels = ['Lusaka', 'Antananarivo', 'Johannesburg', 'Harare', 'Cape Town', 'Lilongwe', 'Maputo']
cols = ['fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia']

# Loop through small questions
#------------------------------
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

# Finalise the subplot
plt.axvline(x=0, color='grey', linestyle='-', zorder=1)  # Add vertical line at zero on the x-axis
plt.xlabel('change in number of heavy rain days (%)', fontsize=12, labelpad=15)
plt.xticks(fontsize=10)
ax.set_yticks(np.arange(1, len(place_names) + 1), place_names, fontsize=11)
ax.set_ylim(0, nplaces+1)

# Part b - Select the second subplot
#------------------------------------
# dry days, diff cities 
ax = plt.subplot(3,2,2)

# Get variable details and collect data for plotting
var = ['precipitation']
seas = ['annual']
big_qs=[11]
i=0
nsmalls = 7
nplaces = nsmalls
medians_all = np.zeros(shape=(nplaces))
lower_errors_all = np.zeros(shape=(nplaces))
upper_errors_all = np.zeros(shape=(nplaces))
place_names = []
y_num = np.arange(1, nplaces + 1)  # y positions for plotting
cnt=0

print(f'Running on '+ var[i])

y_labels = ['Lusaka', 'Antananarivo', 'Johannesburg', 'Harare', 'Cape Town', 'Lilongwe', 'Maputo']
cols = ['fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia']

# Loop through small questions
#------------------------------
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

# Finalise the subplot
plt.axvline(x=0, color='grey', linestyle='-', zorder=1)  # Add vertical line at zero on the x-axis
plt.xlabel('change in number of dry days (%)', fontsize=12, labelpad=15)
plt.xticks(fontsize=10)
ax.set_yticks(np.arange(1, len(place_names) + 1), place_names, fontsize=11)
ax.set_ylim(0, nplaces+1)


# Part c - Select the third subplot
#-----------------------------------
# precip event intensity
ax = plt.subplot(3,2,3)

# Get variable details and collect data for plotting
var = ['precipitation']
seas = ['annual']
big_qs=[13]
i=0
nsmalls = 3
ntypes = nsmalls
medians_all = np.zeros(shape=(ntypes))
lower_errors_all = np.zeros(shape=(ntypes))
upper_errors_all = np.zeros(shape=(ntypes))
place_names = []
y_num = np.arange(1, ntypes + 1)  # y positions for plotting
nplaces = ntypes
cnt=0

print(f'Running on '+ var[i])

y_labels = ['TCs Cat 3+', 'COLs, S Africa', 'MCSs']
cols = ['fuchsia','fuchsia','fuchsia']

# Loop through small questions
#------------------------------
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
for j in range(ntypes):
    median = [medians_all[j]]
    lower_error = [lower_errors_all[j]]
    upper_error = [upper_errors_all[j]]
    y_label = place_names[j]

    # Plot error bars for expert data
    plt.errorbar(median, [y_num[j]], xerr=[lower_error, upper_error], fmt='o', color='fuchsia',
                     markersize=8, elinewidth=2.5)

# Finalise the subplot
plt.axvline(x=0, color='grey', linestyle='-', zorder=1)  # Add vertical line at zero on the x-axis
plt.xlabel('change in intensity of events (%)', fontsize=12, labelpad=15)
plt.xticks(fontsize=10)
ax.set_yticks(np.arange(1, len(place_names) + 1), place_names, fontsize=11)
ax.set_ylim(-1, 5)


# Part d - Select the fourth subplot
#------------------------------------
# freq of strong heat stress, diff cities
ax = plt.subplot(3,2,4)

# Get variable details and collect data for plotting
var = ['heat']
seas = ['annual']
big_qs=[17]
i=0
nsmalls = 3
nplaces = nsmalls
medians_all = np.zeros(shape=(nplaces))
lower_errors_all = np.zeros(shape=(nplaces))
upper_errors_all = np.zeros(shape=(nplaces))
place_names = []
y_num = np.arange(1, nplaces + 1)  # y positions for plotting
cnt=0

print(f'Running on '+ var[i])

y_labels = ['Antananarivo', 'Lilongwe', 'Maputo']
cols = ['fuchsia','fuchsia','fuchsia']

# Loop through small questions
#------------------------------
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

# Finalise the subplot
plt.xlabel('frequency of strong heat stress (% days)', fontsize=12, labelpad=15)
plt.xticks(fontsize=10)
ax.set_yticks(np.arange(1, len(place_names) + 1), place_names, fontsize=11)
ax.set_ylim(-1, 5)


# Part e - Select the fifth subplot
#-----------------------------------
# water shortages, diff places
ax = plt.subplot(3,2,5)

# Get variable details
var = ['water_shortages']
seas = ['annual']
big_qs=[18]
i=0

print(f'Running on '+ var[i]+' and question '+str(big_qs[i]))

# Define details for the plotting order and labels
print(f'Getting deets for cities question '+str(big_qs[i]))
cols = ['fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia','fuchsia']
y_labels = ['Cape Town','Maputo','Lilongwe', 'Lusaka', 'Lesotho', 'Eswatini']
y_num = [1, 2, 3, 4, 5, 6]
nsmalls = len (y_num)
nplaces = nsmalls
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

    
plt.xticks(fontsize=10)
plt.xlabel('years with water shortages (/20)', fontsize=12, labelpad=15)
plt.yticks(np.arange(1, len(y_labels) + 1), y_labels, fontsize=11)
ax.set_ylim(0, nplaces+1)


# Adjust location of subplots and spacing
plt.subplots_adjust(left=0.12, right=0.98, top=0.95, bottom=0.12, wspace=0.6, hspace=0.6)

# Plot labels a to f
for lab in range(len(figlabels)):
    xloc=labpos[lab,0]
    yloc=labpos[lab,1]
    thislab=figlabels[lab]
    plt.figtext(xloc,yloc,thislab,fontsize=14,fontweight='bold')

plt.savefig(plotdir + f'/expert_multipanel_supp.png', dpi=300)

plt.close()
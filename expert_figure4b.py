# Script to plot expert decision makers
# using results from sej method
# single-panel plot for panel b: temperature for different places (countries and cities)

# Import the required libraries
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

# Directory containing the Excel file
exp_directory = './expert_results_dec26'

outdir = './figures/'
plotdir = outdir + 'expert_multipanel/'

# Create the output directory if it doesn't exist
os.makedirs(plotdir, exist_ok=True)

# Part 1 - Open the expert data 
# ------------------------------
expert_data_frames = []

filename = 'SEJ_method_results_IW_all.xlsx'
file_path = os.path.join(exp_directory, filename)

df = pd.read_excel(file_path, engine='openpyxl')
expert_data_frames.append(df)

# Number of rows in file (excluding the header)
num_rows_exp = len(expert_data_frames[0])

# List to store the arrays for each row (array for each question)
arrays_evry_question = []

for row_index in range(0, num_rows_exp):
    question_data = []
    for df in expert_data_frames:
        question_data.append(df.iloc[row_index].tolist())
    arrays_evry_question.append(question_data)

# Part 2 - Plot panel b (temperature for places)
#-----------------------------------------------
g, ax = plt.subplots(figsize=(6.5, 6))

# Get variable details and collect data for plotting
nplaces = 14
medians_all = np.zeros(shape=(nplaces))
lower_errors_all = np.zeros(shape=(nplaces))
upper_errors_all = np.zeros(shape=(nplaces))
place_names = []
y_num = np.arange(1, nplaces + 1)  # y positions for plotting
cnt = 0

var = ['temperature', 'temperature']
seas = ['annual', 'annual']
places = ['countries', 'cities']
big_qs = [4, 5]
nbigs = len(big_qs)

for i in range(nbigs):

    print(f'Running on ' + var[i] + ' and question ' + str(big_qs[i]))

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

        this_question = str(big_qs[i]) + '.' + str(j + 1)
        q_name = 'QoI' + this_question
        print(f'Getting data for question: {q_name}')

        # Get expert data for that question
        #----------------------------------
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
        lower_errors = [medians[k] - fifth_percentiles[k] for k in range(len(medians))]
        upper_errors = [ninety_fth_pciles[k] - medians[k] for k in range(len(medians))]

        # Collect values into arrays
        medians_all[cnt] = medians[0]
        lower_errors_all[cnt] = lower_errors[0]
        upper_errors_all[cnt] = upper_errors[0]
        place_names.append(y_labels[j])
        cnt += 1

# Now sort all collected values by median
sorted_indices = np.argsort(medians_all)
medians_all = np.array(medians_all)[sorted_indices]
lower_errors_all = np.array(lower_errors_all)[sorted_indices]
upper_errors_all = np.array(upper_errors_all)[sorted_indices]
place_names = np.array(place_names)[sorted_indices]

# Loop through places to plot
for j in range(nplaces):
    median = [medians_all[j]]
    lower_error = [lower_errors_all[j]]
    upper_error = [upper_errors_all[j]]

    # Plot error bars for expert data
    ax.errorbar(median, [y_num[j]], xerr=[lower_error, upper_error], fmt='o', color='fuchsia',
                markersize=8, elinewidth=2.5)

ax.set_xlabel('change in annual mean temperature (°C)', fontsize=12, labelpad=15)
ax.tick_params(axis='x', labelsize=10)
ax.set_yticks(np.arange(1, len(place_names) + 1), place_names, fontsize=11)
ax.set_ylim(0, nplaces + 1)

# Adjust layout and spacing
plt.subplots_adjust(left=0.23, right=0.96, top=0.95, bottom=0.20)

# Add legend at bottom
legend_elements = [
    Line2D([0], [0], color='fuchsia', marker='o', linestyle='-', linewidth=2.5,
           markersize=8, label='ssp2-4.5'),
]

g.legend(handles=legend_elements, loc='lower center',
         ncol=1, frameon=True, fancybox=True, facecolor='white', edgecolor='black',
         bbox_to_anchor=(0.595, 0.02),
         borderpad=0.6, fontsize=12)

outpath = os.path.join(plotdir, 'expert_figure4b.png')
plt.savefig(outpath, dpi=300)
print(f'Saved plot to {outpath}')

plt.close()

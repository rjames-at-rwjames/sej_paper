# Script to compare individual expert responses with different SEJ model weighting options
# single-panel plot with option to output results for:
# - QoI 1.8: temp mid century
# - QoI 7.4: precip SON
# - QoI 6.9: precip DJF
# using raw expert data from Dec 26 and SEJ model options from Dec 26
# updated during paper revisions

# Import the required libraries
import argparse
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

outdir = './figures/'
plotdir = outdir + 'expert_weights_raw/'

# Figure and selection options
selected_qoi = '6.9'  # Options: '1.8' (temp mid-century), '7.4' (precip SON), '6.9' (precip DJF)
order_by_median = False  # Set True to order experts (1-21) by median value (descending)
group_by_colour = True  # Set True to group experts by colour (interviewed at bottom, not interviewed above); can be combined with order_by_median
order_sej_by_median = True  # Set True to order SEJ model options by median value (descending)
show_interview_pools = False  # Set True to add EW (interviewed) and EW (not interviewed) summary rows

# SEJ model options to plot (from expert_results_updated_dec26)
sej_options = [
    'EW_all',
    'GW_all',
    'IW_all',
    'EW_noexp5',
    'GW_noexp5',
    'GWopt_noexp5',
    'IW_noexp5',
    'IWopt_noexp5',
]
sej_color_iw_all = 'fuchsia'
sej_color_other = 'black'

# Data on experts interviewed
interviewees = [1,2,8,12,14,15,17,18,21]
emailed = [19]
new_answers_for_precip = [2]
p_changed_answers_temp = [2,14,17]
p_changed_answers_son = [12,14,17]
p_changed_answers_djf = [1,12,18]

# Configuration for each supported QoI
qoi_options = {
    '1.8': {
        'var': 'temperature',
        'xlab': 'change in annual mean temperature (°C)',
        'xlim': (0, 6),
        'zero_line': False,
        'changed_experts': p_changed_answers_temp,
    },
    '7.4': {
        'var': 'precipitation',
        'xlab': 'change in SON precipitation (%)',
        'xlim': (-80, 160),
        'zero_line': True,
        'changed_experts': p_changed_answers_son,
    },
    '6.9': {
        'var': 'precipitation',
        'xlab': 'change in DJF precipitation (%)',
        'xlim': (-70, 70),
        'zero_line': True,
        'changed_experts': p_changed_answers_djf,
    },
}

# Allow optional CLI override via --qoi (e.g. python compare_expert_weights_raw.py --qoi 7.4)
default_qoi = re.sub(r'^QoI', '', str(selected_qoi).strip())
parser = argparse.ArgumentParser(
    description='Compare individual expert responses with SEJ model weighting options for a single QoI (1.8, 7.4, or 6.9).'
)
parser.add_argument(
    '--qoi',
    default=default_qoi,
    choices=list(qoi_options.keys()),
    help="QoI to plot: '1.8', '7.4', or '6.9' (defaults to selected_qoi in script).",
)
parser.add_argument(
    '--order-sej-by-median',
    action='store_true',
    default=order_sej_by_median,
    help='Order SEJ model options by median value (descending).',
)
parser.add_argument(
    '--show-interview-pools',
    action='store_true',
    default=show_interview_pools,
    help='Add EW (interviewed) and EW (not interviewed) pooled summary rows.',
)
args = parser.parse_args()
this_question = args.qoi
order_sej_by_median = args.order_sej_by_median
show_interview_pools = args.show_interview_pools
if this_question not in qoi_options:
    raise ValueError(f"Unsupported QoI '{this_question}'. Choose from: {list(qoi_options.keys())}")

# Create the output directory if it doesn't exist
os.makedirs(plotdir, exist_ok=True)

# Function to extract the numeric part from the filename for sorting
def extract_number(filename):
    match = re.search(r'(\d+)', filename)
    return int(match.group(1)) if match else float('inf')

def ew_linear_pool_quantiles(triplets, overshoot=0.1):
    """Compute (p05, p50, p95) of Cooke's equal-weight linear pool (piecewise linear CDF, 10% overshoot)."""
    vals = [x for t in triplets for x in t]
    lo, hi = min(vals), max(vals)
    span = hi - lo
    L = lo - overshoot * span
    U = hi + overshoot * span

    def expert_cdf(x, p05, p50, p95):
        if x <= L:
            return 0.0
        if x >= U:
            return 1.0
        pts = [(L, 0.0), (p05, 0.05), (p50, 0.50), (p95, 0.95), (U, 1.0)]
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            if x <= x1:
                if x1 == x0:
                    return y1
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return 1.0

    def pool_cdf(x):
        return sum(expert_cdf(x, *t) for t in triplets) / len(triplets)

    def inv(q):
        a, b = L, U
        for _ in range(80):
            mid = 0.5 * (a + b)
            if pool_cdf(mid) < q:
                a = mid
            else:
                b = mid
        return 0.5 * (a + b)

    return inv(0.05), inv(0.50), inv(0.95)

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

# Part 1c - Open the SEJ model data for all weighting options
#------------------------------------------------------------
cfg = qoi_options[this_question]
this_var = cfg['var']
q_name = 'QoI' + this_question

print(f'Running on {this_var}')
print(f'Getting data for question: {q_name}')

sej_qdata = {}
for opt in sej_options:
    dm_filename = f'SEJ_method_results_{opt}.xlsx'
    dm_file_path = os.path.join(dm_directory, dm_filename)
    if not os.path.exists(dm_file_path):
        raise FileNotFoundError(f'SEJ results file not found: {dm_file_path}')
    try:
        df_dm = pd.read_excel(dm_file_path, engine='openpyxl')
    except BadZipFile:
        raise ValueError(f'{dm_filename} is not a valid Excel file.')

    matched_row = None
    for row_index in range(len(df_dm)):
        row_list = df_dm.iloc[row_index].tolist()
        if isinstance(row_list[0], str) and '\t' in row_list[0] and row_list[0].split('\t')[1] == q_name:
            matched_row = row_list
            break

    if matched_row is None:
        raise ValueError(f'Error: Data for question {q_name} not found in {dm_filename}')

    sej_qdata[opt] = matched_row


# Part 2 - Start the plot
# -----------------------
fig_height = 7.2 if show_interview_pools else 6.5
g, ax = plt.subplots(figsize=(11, fig_height))


# Part 3 - Extract and plot data for the selected QoI
# ---------------------------------------------------
# Get raw expert data for this question
# -------------------------------------
qdata_orig = None
for data in arrays_evry_question:
    if data[0][0].split('\t')[1] == q_name:
        qdata_orig = data
        break

if qdata_orig is None:
    raise ValueError(f'Error: Original expert data for question {q_name} not found')

qdata_new = None
for data in arrays_evry_question_new:
    if data[0][0].split('\t')[1] == q_name:
        qdata_new = data
        break

if qdata_new is None:
    raise ValueError(f'Error: Updated expert data for question {q_name} not found')

# Get raw expert data for plot
#-----------------------------
fifth_percentiles = [data[3] for data in qdata_new]
medians = [data[4] for data in qdata_new]
ninety_fth_pciles = [data[5] for data in qdata_new]

# Get values for error plots
lower_errors = [medians[j] - fifth_percentiles[j] for j in range(len(medians))]
upper_errors = [ninety_fth_pciles[j] - medians[j] for j in range(len(medians))]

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
lower_errors_orig = [medians_orig[j] - fifth_percentiles_orig[j] for j in range(len(medians_orig))]
upper_errors_orig = [ninety_fth_pciles_orig[j] - medians_orig[j] for j in range(len(medians_orig))]

# Determine plotting order for experts (0-based indices)
if group_by_colour and order_by_median:
    expert_order = sorted(
        range(len(medians)),
        key=lambda k: (
            get_colour_group(k + 1, this_var),
            pd.isna(medians[k]),
            -medians[k] if not pd.isna(medians[k]) else np.inf,
            k,
        )
    )
elif group_by_colour:
    expert_order = sorted(
        range(len(medians)),
        key=lambda k: (get_colour_group(k + 1, this_var), k)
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

# Plot the individual expert data
# -------------------------------
for pos, k in enumerate(expert_order):
    expert_id = k + 1
    y_pos = pos + 1
    if expert_id in interviewees and expert_id not in new_answers_for_precip:
        ax.errorbar(medians[k], y_pos, xerr=[[lower_errors[k]], [upper_errors[k]]], fmt='o', color='mediumblue', markersize=8, elinewidth=2.5)
    elif expert_id in emailed:
        ax.errorbar(medians[k], y_pos, xerr=[[lower_errors[k]], [upper_errors[k]]], fmt='o', color='green', markersize=8, elinewidth=2.5)
    elif expert_id in new_answers_for_precip:
        if this_var == 'precipitation':
            ax.errorbar(medians[k], y_pos, xerr=[[lower_errors[k]], [upper_errors[k]]], fmt='o', color='limegreen', markersize=8, elinewidth=2.5)
        elif this_var == 'temperature':
            ax.errorbar(medians[k], y_pos, xerr=[[lower_errors[k]], [upper_errors[k]]], fmt='o', color='mediumblue', markersize=8, elinewidth=2.5)
    else:
        ax.errorbar(medians[k], y_pos, xerr=[[lower_errors[k]], [upper_errors[k]]], fmt='o', color='dodgerblue', markersize=8, elinewidth=2.5)

# Plot extra error bar for those experts that changed answers
changed_experts = cfg['changed_experts']
if changed_experts:
    medians_changes = [medians_orig[exp_id - 1] for exp_id in changed_experts]
    lower_errors_changes = [lower_errors_orig[exp_id - 1] for exp_id in changed_experts]
    upper_errors_changes = [upper_errors_orig[exp_id - 1] for exp_id in changed_experts]
    y_changes = [expert_ypos[exp_id] - 0.4 for exp_id in changed_experts]
    ax.errorbar(medians_changes, y_changes, xerr=[lower_errors_changes, upper_errors_changes], fmt='o', color='grey', markersize=6, elinewidth=2)

# Build summary rows above the individual experts
# (starting after one blank separator row at len(medians) + 1)
extra_yticks = [' ']
next_y = len(medians) + 2

if show_interview_pools:
    int_triplets = []
    noint_triplets = []
    for k in range(len(medians)):
        expert_id = k + 1
        p05_val = fifth_percentiles[k]
        med_val = medians[k]
        p95_val = ninety_fth_pciles[k]
        if pd.isna(p05_val) or pd.isna(med_val) or pd.isna(p95_val):
            continue
        triplet = (float(p05_val), float(med_val), float(p95_val))
        if expert_id in interviewees:
            int_triplets.append(triplet)
        elif expert_id not in emailed:
            noint_triplets.append(triplet)

    pool_specs = [
        ('EW (interviewed)', int_triplets, 'mediumblue'),
        ('EW (not interviewed)', noint_triplets, 'dodgerblue'),
    ]
    for pool_label, triplets, pool_color in pool_specs:
        p05_pool, med_pool, p95_pool = ew_linear_pool_quantiles(triplets, overshoot=0.1)
        print(f'{pool_label} (n={len(triplets)}): p05={p05_pool:.3f}, med={med_pool:.3f}, p95={p95_pool:.3f}')
        ax.errorbar(
            med_pool, next_y,
            xerr=[[med_pool - p05_pool], [p95_pool - med_pool]],
            fmt='s', color=pool_color, markersize=7.5, elinewidth=2.5,
        )
        extra_yticks.append(pool_label)
        next_y += 1

    # Add a blank separator row before the SEJ model weighting options
    extra_yticks.append(' ')
    next_y += 1

# Determine plotting order for SEJ model options
if order_sej_by_median:
    sej_order = sorted(
        sej_options,
        key=lambda opt: (
            pd.isna(sej_qdata[opt][4]),
            -float(sej_qdata[opt][4]) if not pd.isna(sej_qdata[opt][4]) else np.inf,
            sej_options.index(opt),
        ),
    )
else:
    sej_order = list(sej_options)

# Plot the SEJ model weighting options
for idx, opt in enumerate(sej_order):
    row = sej_qdata[opt]
    dm_p05 = float(row[3])
    dm_med = float(row[4])
    dm_p95 = float(row[5])
    dm_lower = dm_med - dm_p05
    dm_upper = dm_p95 - dm_med
    y_pos = next_y + idx
    sej_color = sej_color_iw_all if opt == 'IW_all' else sej_color_other
    ax.errorbar(
        dm_med, y_pos,
        xerr=[[dm_lower], [dm_upper]],
        fmt='o', color=sej_color, markersize=8, elinewidth=2.5,
    )
extra_yticks.extend(sej_order)

# Adjust axes to accommodate error bars and labels
ax.set_xlabel(cfg['xlab'], fontsize=12, labelpad=7)
ax.tick_params(axis='x', labelsize=10)
ax.set_yticks(np.arange(1, len(medians) + 1 + len(extra_yticks)))
ax.set_yticklabels(
    [k + 1 for k in expert_order] + extra_yticks,
    fontsize=10,
)
ax.set_xlim(*cfg['xlim'])
if cfg['zero_line']:
    ax.axvline(x=0, color='grey', linestyle='-', zorder=1)  # Add vertical line at zero on the x-axis

# Adjust location of plot and spacing
left_margin = 0.20 if show_interview_pools else 0.15
plt.subplots_adjust(left=left_margin, right=0.69, top=0.95, bottom=0.11)

# Add legend to the right of the plot
legend_elements = [
    Line2D([0], [0], color=sej_color_iw_all, marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='SEJ model (IW_all)'),
    Line2D([0], [0], color=sej_color_other, marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='SEJ model (other)'),
]
if show_interview_pools:
    legend_elements.extend([
        Line2D([0], [0], color='mediumblue', marker='s', linestyle='-', linewidth=2.5,
            markersize=7.5, label='EW pool (interviewed)'),
        Line2D([0], [0], color='dodgerblue', marker='s', linestyle='-', linewidth=2.5,
            markersize=7.5, label='EW pool (not interviewed)'),
    ])
legend_elements.extend([
    Line2D([0], [0], color='green', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='expert (email)'),
    Line2D([0], [0], color='limegreen', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='expert (new estimate)'),
    Line2D([0], [0], color='mediumblue', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='expert (interviewed)'),
    Line2D([0], [0], color='grey', marker='o', linestyle='-', linewidth=2,
        markersize=6, label='estimate pre interview'),
    Line2D([0], [0], color='dodgerblue', marker='o', linestyle='-', linewidth=2.5,
        markersize=8, label='expert (no interview)'),
])

g.legend(handles=legend_elements, loc='center left',
           ncol=1, frameon=True, fancybox=True, facecolor='white', edgecolor='black',
           bbox_to_anchor=(0.71, 0.535),
           borderpad=0.7, fontsize=11.5, handlelength=2)

suffix = ''
if group_by_colour:
    suffix += '_grouped'
if order_by_median:
    suffix += '_ordered'
if order_sej_by_median:
    suffix += '_sejordered'
if show_interview_pools:
    suffix += '_intpools'
outfile = f'compare_expert_weights_raw_{q_name}{suffix}.png'
outpath = os.path.join(plotdir, outfile)
plt.savefig(outpath, dpi=300)
print(f'Saved plot to {outpath}')
plt.close()
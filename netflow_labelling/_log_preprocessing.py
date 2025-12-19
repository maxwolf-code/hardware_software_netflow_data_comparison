import pandas as pd
from datetime import datetime
from os import listdir

def process_logs(prefix_path_run):
    file = 'sim23.log'
    user_dirs = listdir(prefix_path_run)
    user_dirs =  [s for s in user_dirs if 'SimUser' in s]

    for user in user_dirs:
        prefix_path = prefix_path_run+user+'/'
        df_log = pd.read_csv(prefix_path+file, sep=']', on_bad_lines="skip", header=None, names=['timestamp', 'log_level', 'content'])

        ### cleanup brackets ###
        df_log.timestamp = df_log.timestamp.str.replace('[', '')
        df_log.log_level = df_log.log_level.str.replace('[', '')
        print(df_log)

        #### CONVERT TIMESTAMPS ####
        df_log.timestamp = pd.to_datetime(df_log.timestamp, format='%Y-%m-%d_%H-%M-%S.%f')

        ### Filter relevant contents ###
        df_log = df_log.drop(columns=['log_level'])

        ### behaviour labels contain: 'Behaviour command for' ###
        df_log = df_log[df_log.content.str.contains(' Behaviour command for')]

        ### extract important parts of contents aka. the command string ###
        # command str is surrounded by ''
            #\' : ' meta char that needs to be escaped.
            #(.*?) : match everything in a non-greedy way.
            #\' : '  meta char that needs to be escaped.
        df_log['content'] = df_log['content'].str.extract(r"\'(.*?)\'", expand=False)
        #log_counts = df_log.content.value_counts().sort_index()
        #log_counts.to_csv(prefix_path+'log_counts.csv')
        print(df_log)

        ### merge rows "Exectute + timestamp" and "Return + timestamp" ###
        df_list = []    
        for i in range(0,len(df_log),2):
            df_execute = df_log.iloc[i:i+1].reset_index() #'Execute' row
            df_execute.columns = df_execute.columns + '_execute'
            #print(df_execute)
            df_return = df_log.iloc[i+1:i+2].reset_index() #'return' row
            df_return.columns = df_return.columns + '_return'
            #print(df_return)
            df_row = pd.concat([df_execute, df_return], axis=1)
            #print(df_row)
            #quit()
            df_list.append(df_row)

        df_labels = pd.concat(df_list, axis=0, ignore_index=True)
        # sort columns alphabetically
        df_labels = df_labels.reindex(sorted(df_labels.columns), axis=1)
        #print(df_labels)
        #df_labels.to_csv(prefix_path+'log_filtered_merged.csv')

        ### remove unwanted columns for old index values ###
        df_labels.drop(columns=['index_execute', 'index_return'], inplace=True)

        ### check if contents match ###
        df_label_equal = df_labels[df_labels['content_execute'] == df_labels['content_return']]
        print("Original:", len(df_labels), 'Matching:', len(df_label_equal))
        df_labels = df_label_equal

        ### only keep one content col ###
        df_labels.drop(columns=['content_return'], inplace=True)
        df_labels.rename(columns={'content_execute':'label', 'timestamp_execute':'start', 'timestamp_return':'end'}, inplace=True)

        df_labels.to_csv(prefix_path+'command_labels.csv', index=False)
        #print(df_labels)



if __name__ == '__main__':
    prefix_path_run ='../../Datasets/HW-VM-Comparision/hardware_sim_comparision_converted/hardware_sim_comparision/Run08/'

    process_logs(prefix_path_run)

    quit()

    # plotting of data #
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    import numpy as np

    # Step 2: Create the data for the Gantt chart
    tasks = df_labels.label
    start_dates = df_labels.start
    end_dates = df_labels.end

    # Step 3: Initialize the figure and axis
    fig, ax = plt.subplots()

    # Step 4: Set y-axis tick labels
    ax.set_yticks(np.arange(len(tasks)))
    ax.set_yticklabels(tasks)

    # Step 5: Plot each task as a horizontal bar
    for i in range(len(tasks)):
        #start_date = pd.to_datetime(start_dates[i])
        #end_date = start_date + pd.DateOffset(days=durations[i])
        ax.barh(i, end_dates[i] - start_dates[i], left=start_dates[i], height=0.5, align='center')

    # Step 6: Set x-axis limits
    min_date = pd.to_datetime(min(start_dates))
    max_date = pd.to_datetime(max(end_dates))
    ax.set_xlim(min_date, max_date)

    # Step 7: Customize the chart
    ax.xaxis_date()
    ax.xaxis.set_major_locator(mdates.HourLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d-%H:%M:%S'))
    ax.set_xlabel('Date')
    ax.set_ylabel('Tasks')
    ax.set_title('Basic Gantt Chart')

    # Step 8: Display the chart
    plt.grid(True)
    plt.show()


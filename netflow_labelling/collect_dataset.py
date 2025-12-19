from os import listdir, makedirs
import shutil

def iterate_and_copy(prefix_path):

    store_path = prefix_path+'/comparision_samples/'
    makedirs(store_path, exist_ok=True)
    #iterate dirs to get paths of all datasets
    for run in listdir(prefix_path):
        if 'Run' in run:
            run_path = prefix_path+run+'/iterations_netflow_labels_nProbe/'
            try:
                for nf in listdir(run_path):
                    #copy all datasets files to new destinations    
                    source_path = run_path+nf
                    dest_path = store_path+nf
                    print("Copy:", source_path, dest_path)
                    shutil.copyfile(source_path, dest_path)
            except:
                print("path does not exist: ", run_path)



           


if __name__ == '__main__':
    prefix_path ='../../Datasets/HW-VM-Comparision/software_sim_comparision/'#Run08/'
    iterate_and_copy(prefix_path)

    prefix_path ='../../Datasets/HW-VM-Comparision/hardware_sim_comparision/'#Run08/'
    iterate_and_copy(prefix_path)

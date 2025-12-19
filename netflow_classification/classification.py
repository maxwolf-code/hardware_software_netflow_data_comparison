import numpy as np
import pandas as pd
import netflow_encoding

from sklearn.ensemble import RandomForestClassifier 
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import cross_validate
from sklearn.metrics import accuracy_score, f1_score, recall_score, precision_score, matthews_corrcoef
import argparse
import xgboost as xgb
from sklearn.metrics import classification_report
    

def evalute_model(clf, X, y, label_list):
        y_pred = clf.predict(X)
        scores = {
                'test_Acc' : accuracy_score(y, y_pred),
                'test_Prec-weighted' : precision_score(y, y_pred, average='weighted'),
                'test_Rec-weighted' : recall_score(y, y_pred, average='weighted'),
                'test_F1-weighted' : f1_score(y, y_pred, average='weighted'),
                'MCC' : matthews_corrcoef(y, y_pred),
                }

        #print(df)
        report_dict = classification_report(y, y_pred, target_names=label_list, output_dict=True)
        for cls_key in report_dict.keys():
            if isinstance(report_dict[cls_key], dict) and ('f1-score' in report_dict[cls_key]):
                cls_f1 = report_dict[cls_key]['f1-score']
                print(cls_key,cls_f1)
                scores.update({'f1_'+cls_key:round(cls_f1,4)})
        
        #print(scores)
        df = pd.DataFrame([scores])
        return df


def train_test_model(models, enc_name, enc_data_1, ds_name1, enc_data_2, ds_name2, label_list):
    for clf_name, clf in models.items():
        print("TEST MODEL",clf_name)
        y1 = enc_data_1['Major_Label']
        x1_features = list(enc_data_1.columns)
        x1_features.remove('Major_Label')
        X1 = enc_data_1[x1_features]
        X1 = X1.values
        y1 = y1.values

        y2 = enc_data_2['Major_Label']
        x2_features = list(enc_data_2.columns)
        x2_features.remove('Major_Label')
        X2 = enc_data_2[x2_features]
        X2 = X2.values
        y2 = y2.values

        print(X1.shape, y1.shape)
        print(X2.shape, y2.shape)

        #quit()
        #train ds1, test ds 2
        clf_1 = clf.fit(X1, y1)
        scores1 = evalute_model(clf_1, X2, y2, label_list)
        scores1['dataset_train'] = ds_name1
        scores1['dataset_train_len'] = len(enc_data_1)
        scores1['dataset_test'] = ds_name2
        scores1['dataset_test_len'] = len(enc_data_2)
        
        #train ds2, test ds1
        clf_2 = clf.fit(X2, y2)
        scores2 = evalute_model(clf_2, X1, y1, label_list)
        scores2['dataset_train'] = ds_name2
        scores2['dataset_train_len'] = len(enc_data_2)
        scores2['dataset_test'] = ds_name1
        scores2['dataset_test_len'] = len(enc_data_1)
        
        scores = pd.concat([scores1,scores2], axis=0, ignore_index=True)
        scores['model'] = clf_name
        scores['encoding'] = enc_name
        #print(scores)
        scores.to_csv('netflow_classification/results/'+enc_name+'___'+ds_name1+'___'+ds_name2+'___'+clf_name+'.csv')



def run_kfold_cross(models, enc_data, enc_name, ds_name):
    for clf_name, clf in models.items():
        print("TEST MODEL",clf_name)

        #TODO filter normal data for X and Y for unsupervised
        y = enc_data['Major_Label']
        x_features = list(enc_data.columns)
        x_features.remove('Major_Label')
        X = enc_data[x_features]

        X = X.values
        y = y.values
        scoring = {
            'Acc': 'accuracy',
            'Prec-weighted': 'precision_weighted',
            'Rec-weighted': 'recall_weighted',
            'F1-weighted': 'f1_weighted',
            'MCC' : 'matthews_corrcoef',
            }
        scores = cross_validate(clf, X, y, scoring=scoring,
                                cv=5, return_train_score=False, verbose=1, n_jobs=1)

        scores = pd.DataFrame(scores)
        scores['model'] = clf_name
        scores['dataset'] = ds_name
        scores['dataset_len'] = len(enc_data)
        scores['encoding'] = enc_name
        #print(scores)
        scores.to_csv('netflow_classification/results/'+enc_name+'___'+ds_name+'___'+clf_name+'.csv')


if __name__=='__main__':

    parser = argparse.ArgumentParser()
    parser.add_argument("-a", "--ds1", required=True, default=0)
    parser.add_argument("-b", "--ds2", required=False, default=None)
   
    args = parser.parse_args()
    #ds_1 = int(args.ds1)
    ds_1 = args.ds1
    #ds_name1 = 'ds1'
    ds_name1 = ds_1.split('/')[-1].split('.')[0]
    #ds_name2 = 'ds2'

    BOOL_SEC_DS = False

    COLUMNS_USED = [            #'IPV4_SRC_ADDR', 
                                'L4_SRC_PORT', 
                                #'IPV4_DST_ADDR', 
                                'L4_DST_PORT',
                                'PROTOCOL', 
                                #'L7_PROTO',
                                'IN_BYTES', 'OUT_BYTES', 
                                'IN_PKTS', 'OUT_PKTS',
                                'TCP_FLAGS', 
                                'FLOW_DURATION_MILLISECONDS', 
                                'Major_Label',
                                ]
    
    path1 = ds_1
    nrows = None
    cls_jobs = 1#-1
    print('LOAD: ', path1)
    df = pd.read_csv(path1, on_bad_lines='skip', index_col=None, header=0, nrows=nrows, usecols=COLUMNS_USED) #skips bad lines with wrong number of cols
    
    if args.ds2 is not None:
        print("Apply TRTS and TSTR setting..")
        #ds_2 = int(args.ds2)
        ds_2 = args.ds2
        ds_name2 = ds_2.split('/')[-1].split('.')[0]

        path2 = ds_2
        print('LOAD: ', path2)
        df_2 = pd.read_csv(path2, on_bad_lines='skip', index_col=None, header=0, nrows=nrows, usecols=COLUMNS_USED) #skips bad lines with wrong number of cols
        BOOL_SEC_DS = True
    else:
        print("Apply k-fold-cross setting..")

    enc_dict = {'min-max': netflow_encoding.encoding_min_max_global}

    for enc_name, enc_func in enc_dict.items():
        
        supervised_models = {
                            'KNN' : KNeighborsClassifier(n_neighbors=5,n_jobs=cls_jobs),
                            'DTree' : DecisionTreeClassifier(),
                            'RF' : RandomForestClassifier(n_jobs=cls_jobs),
                            'SVM' : SVC(C=0.9),
                            'MLP':  MLPClassifier(alpha=0.0001, max_iter=500, random_state=42, early_stopping=True, activation='tanh'),
                            'XGBoost': xgb.XGBClassifier(n_jobs=cls_jobs),
                            }

        print('TEST ENCODING:', enc_name)

        #encode_labels
        df = df[df['Major_Label'] != '---'] #filter for labelled data

        
        label_list = df['Major_Label'].unique()
        #print(label_list)
        #quit()
        print(df['Major_Label'].value_counts())

        for idx, label in enumerate(label_list):
            df.loc[(df['Major_Label']==label), 'Major_Label'] = idx
        
        df['Major_Label'] = df['Major_Label'].astype(int)
        print(df['Major_Label'].value_counts())

        enc_data = enc_func(df.copy())
        
        if BOOL_SEC_DS == False:
            run_kfold_cross(supervised_models, enc_data, enc_name, ds_name1)
        
        else:
            df_2 = df_2[df_2['Major_Label'] != '---'] #filter for labelled data
            print(df_2['Major_Label'].value_counts())

            for idx, label in enumerate(label_list):
                df_2.loc[(df_2['Major_Label']==label), 'Major_Label'] = idx
            df_2['Major_Label'] = df_2['Major_Label'].astype(int)
            
            print(df_2['Major_Label'].value_counts())   

            enc_data2 = enc_func(df_2.copy())
            train_test_model(supervised_models, enc_name, enc_data, ds_name1, enc_data2, ds_name2, label_list)

    

        
from pathlib import Path
import json, warnings
import joblib, numpy as np, pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score, GridSearchCV, RandomizedSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score,precision_score,recall_score,f1_score,roc_auc_score,confusion_matrix)
from sklearn.inspection import permutation_importance
from xgboost import XGBClassifier
from src.data import read_orders, clean_orders
from src.features import build_features
from src.segments import build_segments
ROOT=Path(__file__).resolve().parents[1]

def metrics(y,pred,proba):
    return {'accuracy':float(accuracy_score(y,pred)),'precision':float(precision_score(y,pred,zero_division=0)), 'recall':float(recall_score(y,pred,zero_division=0)), 'f1':float(f1_score(y,pred,zero_division=0)), 'roc_auc':float(roc_auc_score(y,proba)), 'confusion_matrix':confusion_matrix(y,pred).tolist()}

def run_training():
    raw=read_orders(); clean=clean_orders(raw); clean.to_csv(ROOT/'data/processed/orders_clean.csv',index=False)
    feats=build_features(clean)
    seg,orders_seg,summary,seg_scores=build_segments(clean)
    seg.to_csv(ROOT/'data/processed/customer_segments.csv',index=False)
    orders_seg=feats.merge(clean[['order_id','city_tier']],on='order_id').merge(seg[['customer_id','segment_id','segment']],on='customer_id',how='left')
    segment_dummies=pd.get_dummies(orders_seg['segment'],prefix='segment',dtype=int)
    orders_seg=pd.concat([orders_seg,segment_dummies],axis=1)
    orders_seg.to_csv(ROOT/'data/processed/orders_model.csv',index=False)
    summary.to_csv(ROOT/'data/processed/segment_profiles.csv',index=False)
    # Model features: drop identifiers, target and the non-numeric distance label.
    X=orders_seg.drop(columns=['order_id','customer_id','refund_requested','segment','segment_id','distance_band','city_tier'],errors='ignore')
    X=X.select_dtypes(include=[np.number]).replace([np.inf,-np.inf],np.nan).fillna(0)
    y=orders_seg.refund_requested.astype(int)
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
    baseline={'accuracy':float((yte==0).mean()),'positive_recall':0.0}
    cv=StratifiedKFold(n_splits=5,shuffle=True,random_state=42)
    lr=Pipeline([('scale',StandardScaler()),('model',LogisticRegression(max_iter=2000,class_weight='balanced',random_state=42))])
    rf=RandomForestClassifier(n_estimators=80,max_depth=8,min_samples_leaf=2,oob_score=True,n_jobs=1,class_weight='balanced',random_state=42)
    xgb=XGBClassifier(n_estimators=80,max_depth=3,learning_rate=.05,subsample=.85,colsample_bytree=.85,reg_lambda=2,eval_metric='logloss',n_jobs=1,random_state=42)
    candidates={'LogisticRegression':lr,'RandomForest':rf,'XGBoost':xgb}
    initial={}; cv_scores={}
    for name,m in candidates.items():
        m.fit(Xtr,ytr); prob=m.predict_proba(Xte)[:,1]; pred=(prob>=.5).astype(int)
        initial[name]=metrics(yte,pred,prob)
        train_auc=float(roc_auc_score(ytr,m.predict_proba(Xtr)[:,1]))
        scores=cross_val_score(m,Xtr,ytr,cv=cv,scoring='roc_auc',n_jobs=1); cv_scores[name]={'train_roc_auc':train_auc,'mean':float(scores.mean()),'std':float(scores.std()),'train_cv_gap':float(train_auc-scores.mean())}
    rf_search=GridSearchCV(RandomForestClassifier(oob_score=True,n_jobs=1,class_weight='balanced',random_state=42),{'n_estimators':[10,15,20],'max_depth':[3,5,7]},scoring='roc_auc',cv=cv,n_jobs=1)
    rf_search.fit(Xtr,ytr)
    xgb_search=RandomizedSearchCV(XGBClassifier(eval_metric='logloss',n_jobs=1,random_state=42),{'n_estimators':[40,60,80],'max_depth':[2,3,4],'learning_rate':[.03,.06],'subsample':[.8,1.0]},n_iter=3,scoring='roc_auc',cv=cv,random_state=42,n_jobs=1)
    xgb_search.fit(Xtr,ytr)
    tuned={'RandomForest':{'best_params':rf_search.best_params_,'cv_roc_auc':float(rf_search.best_score_),'model':rf_search.best_estimator_},'XGBoost':{'best_params':xgb_search.best_params_,'cv_roc_auc':float(xgb_search.best_score_),'model':xgb_search.best_estimator_}}
    champ_name=max(tuned,key=lambda n:tuned[n]['cv_roc_auc']); champ=tuned[champ_name]['model']; prob=champ.predict_proba(Xte)[:,1]
    # The task explicitly requests the threshold table on the test set; document this limitation.
    thresholds={}
    for t in [.2,.3,.4,.5]:
        pred=(prob>=t).astype(int); fp=int(((pred==1)&(yte==0)).sum()); fn=int(((pred==0)&(yte==1)).sum())
        thresholds[str(t)]={**metrics(yte,pred,prob),'false_positives':fp,'false_negatives':fn,'cost_inr':fp*15+fn*120}
    chosen=min(thresholds,key=lambda t:thresholds[t]['cost_inr'])
    global RISK_THRESHOLD
    RISK_THRESHOLD=float(chosen)
    # Persist champion and baseline version bundles with aligned feature columns.
    joblib.dump({'model':lr,'feature_columns':list(X.columns),'name':'LogisticRegression'},ROOT/'models/model_v1.pkl')
    joblib.dump({'model':champ,'feature_columns':list(X.columns),'name':champ_name},ROOT/'models/model_v2.pkl')
    # Fairness by city tier at chosen threshold.
    pred=(prob>=RISK_THRESHOLD).astype(int); test=orders_seg.loc[Xte.index].copy(); test['pred']=pred
    fairness={}
    for tier,g in test.groupby('city_tier'):
        fairness[tier]={'n':len(g),'positives':int(g.refund_requested.sum()),'predicted_risky_share':float(g.pred.mean()),'recall':float(recall_score(g.refund_requested,g.pred,zero_division=0)),'precision':float(precision_score(g.refund_requested,g.pred,zero_division=0))}
    # importance and regularization diagnostics
    perm=permutation_importance(champ,Xte,yte,n_repeats=2,random_state=42,scoring='roc_auc',n_jobs=1)
    imp=pd.DataFrame({'feature':X.columns,'impurity_importance':getattr(champ,'feature_importances_',np.zeros(X.shape[1])),'permutation_importance':perm.importances_mean}).sort_values('impurity_importance',ascending=False).head(10)
    imp.to_csv(ROOT/'data/processed/feature_importance.csv',index=False)
    lr_l1=Pipeline([('scale',StandardScaler()),('model',LogisticRegression(penalty='l1',solver='liblinear',C=.5,max_iter=2000,class_weight='balanced',random_state=42))]).fit(Xtr,ytr)
    lr_l2=Pipeline([('scale',StandardScaler()),('model',LogisticRegression(penalty='l2',solver='lbfgs',C=.5,max_iter=2000,class_weight='balanced',random_state=42))]).fit(Xtr,ytr)
    zeros=int((lr_l1.named_steps['model'].coef_[0]==0).sum())
    report={'rows':len(clean),'target_positive_rate':float(y.mean()),'segment_scores':seg_scores,'segment_profiles':summary.to_dict('records'),'baseline':baseline,'initial_metrics':initial,'cv_scores':cv_scores,'tuning':{k:{'best_params':v['best_params'],'cv_roc_auc':v['cv_roc_auc']} for k,v in tuned.items()},'champion':champ_name,'champion_test_at_0_5':metrics(yte,(prob>=.5).astype(int),prob),'thresholds':thresholds,'chosen_threshold':RISK_THRESHOLD,'fairness':fairness,'feature_importance':imp.to_dict('records'),'l1_zero_coefficients':zeros,'n_features':X.shape[1],'rf_oob':float(rf.oob_score_),'train_rows':len(Xtr),'test_rows':len(Xte)}
    (ROOT/'models'/'training_results.json').write_text(json.dumps(report,indent=2))
    return report

if __name__=='__main__':
    print(json.dumps(run_training(),indent=2))

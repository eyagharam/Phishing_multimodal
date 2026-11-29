"""Modèles et évaluations v2 (CPU).

Modalités (têtes légères sur représentations explicites ou gelées) :
  URL, URL+POP (avec popularité Tranco, ablation), HTML (structure), TEXT (TF-IDF du texte visible),
  TECH (mesures techniques), IMAGE (embedding CLIP gelé).
Fusions :
  FUSION_MEAN   moyenne des scores disponibles (équivalent de l'ancien M1) ;
  FUSION_STACK  régression logistique sur scores hors-pli + masques + indices de cohérence marque/domaine
                (poids lisibles = contribution de chaque modalité) ;
  FUSION_STACK_NOTEXT  même tête sans TEXT (exportable vers l'application) ;
  FUSION_STACK_POP     variante avec URL+POP ;
  FUSION_EARLY  gradient boosting sur toutes les caractéristiques + scores hors-pli texte/image.
Protocoles : P1 groupé aléatoire (plusieurs graines), P2 temporel (test = scans à partir de la coupure),
P3 leave-one-source-out. Seuils choisis sur validation (F1 max) ; le test ne sert qu'à mesurer.
"""
import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score,roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

log=logging.getLogger('pack')
UNIMODAL=('URL','URL+POP','HTML','TEXT','TECH','IMAGE')
AVAIL={'URL':'avail__url','URL+POP':'avail__url','HTML':'avail__html','TEXT':'avail__html','TECH':'avail__tech','IMAGE':'avail__clip'}
FLAGS=('url__brand_impersonation','html__title_brand_mismatch','html__login_form_brand_mismatch','vis__brand_mismatch',
       'vis__brand_prob','vis__generic_prob')
STACK_SETS={'FUSION_STACK':('URL','HTML','TEXT','TECH','IMAGE'),'FUSION_STACK_NOTEXT':('URL','HTML','TECH','IMAGE'),
            'FUSION_STACK_POP':('URL+POP','HTML','TEXT','TECH','IMAGE')}
MEAN_SET=('URL','HTML','TEXT','TECH','IMAGE')


# ----------------------------------------------------------------------------- préparation
def prepare(features,clip):
    df=features.copy()
    df['label']=df.label_id.astype(int);df['doc']=(df.title.fillna('')+' '+df.text.fillna('')).str.strip()
    df['avail__clip']=0.
    emb=None
    if clip is not None:
        from src.v2.features import official
        from src.v2.vision import BRAND_THRESHOLD,brand_names
        index={s:i for i,s in enumerate(clip['ids'])};rows=df.scan_id.map(index)
        ok=rows.notna().to_numpy();df.loc[ok,'avail__clip']=1.
        emb=np.zeros((len(df),clip['emb'].shape[1]),np.float32);emb[ok]=clip['emb'][rows[ok].astype(int)]
        names=brand_names();bp=np.zeros((len(df),clip['brand'].shape[1]),np.float32);bp[ok]=clip['brand'][rows[ok].astype(int)]
        gen=np.full(len(df),np.nan);gen[ok]=clip['generic'][rows[ok].astype(int)]
        top=bp.argmax(axis=1);prob=bp.max(axis=1)
        df['vis__brand_prob']=np.where(ok,prob,np.nan);df['vis__generic_prob']=gen
        df['vis__brand']=np.where(ok&(prob>=BRAND_THRESHOLD)&(prob>np.nan_to_num(gen)),[names[i] for i in top],'')
        df['vis__brand_mismatch']=[float(bool(b) and not official(b,g)) if o else np.nan
                                   for b,g,o in zip(df.vis__brand,df.registered_domain if 'registered_domain' in df else df.group,ok)]
    for flag in FLAGS:
        if flag not in df:df[flag]=np.nan
    tech=[c for c in df if c.startswith(('tech__','auto__'))]
    # Candidate schema only; availability/variance filtering is fitted inside each authorized training fold.
    cols={'URL':[c for c in df if c.startswith('url__')],'HTML':[c for c in df if c.startswith('html__')],'TECH':tech}
    cols['URL+POP']=cols['URL']+[c for c in df if c.startswith('pop__')]
    cols['EARLY']=cols['URL']+cols['HTML']+cols['TECH']+[f for f in FLAGS if f.startswith('vis__')]
    return df,emb,cols


def gbm(seed):
    return HistGradientBoostingClassifier(max_iter=300,learning_rate=.08,max_leaf_nodes=31,l2_regularization=1.,
        class_weight='balanced',early_stopping=False,random_state=seed)


class Modality:
    """Ajuste/prédit une modalité sur les seules lignes où elle est disponible (NaN ailleurs)."""
    def __init__(self,name,cols,seed,tfidf=None,emb=None):
        self.name=name;self.cols=cols;self.seed=seed;self.tfidf=tfidf;self.emb=emb;self.model=None

    def X(self,df,idx):
        if self.name=='TEXT':return self.tfidf[idx]
        if self.name=='IMAGE':return self.emb[idx]
        return df.iloc[idx][self.cols].to_numpy(np.float32)

    def fit(self,df,idx):
        idx=idx[df.iloc[idx][AVAIL[self.name]].to_numpy()>0]
        y=df.label.to_numpy()[idx]
        if self.name=='TECH':
            block=df.iloc[idx][self.cols]
            self.cols=[c for c in self.cols if block[c].notna().mean()>=.01 and block[c].nunique(dropna=True)>1]
            if not self.cols:return self
        if len(idx)<20 or len(set(y))<2:self.model=None;return self
        if self.name=='TEXT':self.model=LogisticRegression(C=4,max_iter=2000,class_weight='balanced',solver='liblinear')
        elif self.name=='IMAGE':self.model=make_pipeline(StandardScaler(),LogisticRegression(C=.5,max_iter=3000,class_weight='balanced'))
        else:self.model=gbm(self.seed)
        self.model.fit(self.X(df,idx),y);return self

    def predict(self,df,idx):
        out=np.full(len(idx),np.nan)
        if self.model is None:return out
        ok=df.iloc[idx][AVAIL[self.name]].to_numpy()>0
        if ok.any():out[ok]=self.model.predict_proba(self.X(df,idx[ok]))[:,1]
        return out


def meta_matrix(df,idx,scores,names):
    parts=[]
    for name in names:
        s=scores[name];mask=np.isfinite(s).astype(np.float32)
        logit=np.log(np.clip(np.nan_to_num(s,nan=.5),1e-4,1-1e-4)/(1-np.clip(np.nan_to_num(s,nan=.5),1e-4,1-1e-4)))
        parts+= [logit*mask,mask]
    flags=df.iloc[idx][list(FLAGS)].to_numpy(np.float32)
    parts+= [np.nan_to_num(flags,nan=0.),np.isfinite(flags).astype(np.float32)]
    return np.column_stack(parts)


def meta_names(names):
    return [f'{n}:{k}' for n in names for k in ('score','disponible')]+[f'{f}' for f in FLAGS]+[f'{f}:disponible' for f in FLAGS]


# ----------------------------------------------------------------------------- entraînement d'un protocole
def fit_protocol(df,emb,cols,split,seed,folds,allow_popularity=True):
    """split : array 'train'/'val'/'test'. Retourne scores par modèle sur val/test + objets ajustés."""
    tr=np.flatnonzero(split=='train');te=np.flatnonzero(split=='test')
    roles=grouped_split(df,(.5,.5),seed+101,('val','cal'),split=='val')
    va=np.flatnonzero(roles=='val');cal=np.flatnonzero(roles=='cal')
    if len(va)==0 or len(cal)==0 or df.label.iloc[tr].nunique()<2 or df.label.iloc[va].nunique()<2:
        raise ValueError('NOT_FEASIBLE: training and threshold validation need both classes; independent calibration must be nonempty')
    vectorizer=TfidfVectorizer(max_features=100000,ngram_range=(1,2),min_df=3,sublinear_tf=True,
                               token_pattern=r'(?u)\b[^\W\d_]{2,}\b',dtype=np.float32)
    vectorizer.fit(df.doc.iloc[tr][df.avail__html.iloc[tr].to_numpy()>0])
    tfidf=vectorizer.transform(df.doc)
    available=[m for m in UNIMODAL if not (m=='IMAGE' and emb is None) and (allow_popularity or m!='URL+POP')]
    make=lambda m:Modality(m,cols.get(m,[]),seed,tfidf,emb)
    # Scores hors-pli sur train pour les fusions apprises.
    oof={m:np.full(len(tr),np.nan) for m in available}
    groups=df.group.to_numpy()[tr]
    for k,(a,b) in enumerate(GroupKFold(n_splits=folds).split(tr,groups=groups)):
        # Fresh TF-IDF vocabulary/IDF inside the inner training fold, never its held-out documents.
        fold_vectorizer=TfidfVectorizer(max_features=100000,ngram_range=(1,2),min_df=3,sublinear_tf=True,token_pattern=r'(?u)\b[^\W\d_]{2,}\b',dtype=np.float32)
        fit_ids=tr[a][df.avail__html.iloc[tr[a]].to_numpy()>0]
        fold_vectorizer.fit(df.doc.iloc[fit_ids]);fold_tfidf=fold_vectorizer.transform(df.doc)
        for m in available:
            inner=Modality(m,cols.get(m,[]),seed,fold_tfidf if m=='TEXT' else tfidf,emb)
            oof[m][b]=inner.fit(df,tr[a]).predict(df,tr[b])
        del fold_tfidf,fold_vectorizer
    fitted={m:make(m).fit(df,tr) for m in available}
    scores={part:{m:fitted[m].predict(df,idx) for m in available} for part,idx in [('val',va),('cal',cal),('test',te)]}
    y=df.label.to_numpy()
    for fusion,names in STACK_SETS.items():
        if fusion=='FUSION_STACK_POP' and not allow_popularity:continue
        names=[n for n in names if n in available]
        head=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000,class_weight='balanced'))
        head.fit(meta_matrix(df,tr,oof,names),y[tr])
        for part,idx in (('val',va),('cal',cal),('test',te)):scores[part][fusion]=head.predict_proba(meta_matrix(df,idx,scores[part],names))[:,1]
        fitted[fusion]=(head,names)
    for part in ('val','cal','test'):
        stack=np.column_stack([scores[part][m] for m in MEAN_SET if m in available])
        with np.errstate(all='ignore'):scores[part]['FUSION_MEAN']=np.nanmean(stack,axis=1)
    # Fusion précoce : toutes les caractéristiques + scores hors-pli texte/image.
    extra=[m for m in ('TEXT','IMAGE') if m in available]
    early_columns=[c for c in cols['EARLY'] if df.iloc[tr][c].nunique(dropna=True)>1]
    def early_X(idx,src):return np.column_stack([df.iloc[idx][early_columns].to_numpy(np.float32)]+[src[m] for m in extra])
    early=gbm(seed).fit(early_X(tr,oof),y[tr]);fitted['FUSION_EARLY']=early
    for part,idx in (('val',va),('cal',cal),('test',te)):scores[part]['FUSION_EARLY']=early.predict_proba(early_X(idx,scores[part]))[:,1]
    return dict(scores=scores,fitted=fitted,idx=dict(train=tr,val=va,cal=cal,test=te),vectorizer=vectorizer,early_columns=early_columns)


# ----------------------------------------------------------------------------- métriques
def best_threshold(y,s):
    ok=np.isfinite(s);y=y[ok];s=s[ok]
    if len(set(y))<2:return .5
    from sklearn.metrics import precision_recall_curve
    p,r,t=precision_recall_curve(y,s);f1=2*p[:-1]*r[:-1]/np.maximum(p[:-1]+r[:-1],1e-12)
    return float(t[np.argmax(f1)])


def metrics(y,s,threshold):
    ok=np.isfinite(s);yy=y[ok];ss=s[ok];out=dict(n=int(ok.sum()),coverage=float(ok.mean()) if len(s) else np.nan,
        prevalence=float(yy.mean()) if len(yy) else np.nan,threshold=threshold)
    if len(yy)==0:return out
    p=ss>=threshold;tp=int((p&(yy==1)).sum());fp=int((p&(yy==0)).sum());fn=int((~p&(yy==1)).sum());tn=int((~p&(yy==0)).sum())
    out.update(TP=tp,FP=fp,FN=fn,TN=tn,precision=tp/max(tp+fp,1),recall=tp/max(tp+fn,1) if tp+fn else np.nan,
               FPR=fp/max(fp+tn,1) if fp+tn else np.nan,F1=2*tp/max(2*tp+fp+fn,1),mean_score=float(ss.mean()))
    out['FNR']=1-out['recall'] if tp+fn else np.nan
    if len(set(yy))==2:out.update(AP=average_precision_score(yy,ss),ROC_AUC=roc_auc_score(yy,ss))
    return out


def evaluate(df,run,protocol,seed):
    y=df.label.to_numpy();va=run['idx']['val'];te=run['idx']['test'];rows=[]
    common=np.all([np.isfinite(run['scores']['test'][m]) for m in run['scores']['test'] if m in UNIMODAL and m!='URL+POP'],axis=0)
    for model in run['scores']['test']:
        t=best_threshold(y[va],run['scores']['val'][model]);s=run['scores']['test'][model]
        rows.append(dict(protocol=protocol,seed=seed,model=model,cohort='test_disponible',**metrics(y[te],s,t)))
        rows.append(dict(protocol=protocol,seed=seed,model=model,cohort='test_commun',**metrics(y[te][common],s[common],t)))
    return rows,common


def bootstrap_ap(df,run,common,reference,others,reps,seed):
    y=df.label.to_numpy()[run['idx']['test']][common];groups=df.group.to_numpy()[run['idx']['test']][common]
    uniq,inverse=np.unique(groups,return_inverse=True);members=[np.flatnonzero(inverse==g) for g in range(len(uniq))]
    rng=np.random.default_rng(seed);s=run['scores']['test'];rows=[];draws={m:[] for m in others}
    for _ in range(reps):
        pick=np.concatenate([members[g] for g in rng.integers(0,len(uniq),len(uniq))])
        if len(set(y[pick]))<2:continue
        ref=average_precision_score(y[pick],s[reference][common][pick])
        for m in others:draws[m].append(ref-average_precision_score(y[pick],s[m][common][pick]))
    point=average_precision_score(y,s[reference][common])
    for m in others:
        d=np.array(draws[m])
        rows.append(dict(reference=reference,compared=m,AP_difference=point-average_precision_score(y,s[m][common]),
                         lower95=float(np.quantile(d,.025)),upper95=float(np.quantile(d,.975)),replicates=len(d),groups=len(uniq)))
    return rows


def conformal(df,run,model,alphas=(.05,.02)):
    y=df.label.to_numpy();va=run['idx']['cal'];te=run['idx']['test']
    sv=run['scores']['cal'][model];st=run['scores']['test'][model];rows=[]
    yv=y[va];score_true=np.where(yv==1,sv,1-sv)
    # Group-max calibration: observations of one site are not treated as independent draws.
    nonconformity=pd.DataFrame({'group':df.group.iloc[va].to_numpy(),'score':1-score_true}).dropna()
    group_scores=nonconformity.groupby('group').score.max().to_numpy();n=len(group_scores)
    for alpha in alphas:
        rank=int(np.ceil((n+1)*(1-alpha)))
        q=float(np.sort(group_scores)[rank-1]) if n and rank<=n else float('inf')
        in1=(1-st)<=q;in0=st<=q;decided=in1^in0;pred=np.where(in1&~in0,1,0)
        yt=y[te];valid=np.where(yt==1,in1,in0)
        rows.append(dict(model=model,alpha=alpha,calibration_groups=n,coverage_guarantee_established=False,mean_set_size=float((in0.astype(int)+in1.astype(int)).mean()),empty_sets=int((~in0&~in1).sum()),decided_fraction=float(decided.mean()),
            error_when_decided=float((pred[decided]!=yt[decided]).mean()) if decided.any() else np.nan,
            set_coverage=float(valid.mean()),abstentions=int((~decided).sum()),n=len(st)))
    return rows


# ----------------------------------------------------------------------------- protocoles
def grouped_split(df,fractions,seed,names=('train','val','test'),mask=None):
    rng=np.random.default_rng(seed);mask=np.ones(len(df),bool) if mask is None else mask
    groups=np.array(sorted(set(df.group[mask])),dtype=object);rng.shuffle(groups);bounds=np.cumsum(fractions)/np.sum(fractions)
    role={g:names[int(np.searchsorted(bounds,(i+.5)/len(groups)))] for i,g in enumerate(groups)}
    out=np.full(len(df),'',object);out[mask]=df.group[mask].map(role).to_numpy();return out


def run_all(features,clip,out,seeds=(0,1,2),bootstrap_reps=200,cutoff='2026-08-01',sanity_file=None,bootstrap=None):
    bootstrap_reps=bootstrap if bootstrap is not None else bootstrap_reps
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    df,emb,cols=prepare(features,clip)
    json.dump({k:v for k,v in cols.items()},open(out/'feature_columns.json','w',encoding='utf-8'),indent=1)
    metric_rows=[];boot_rows=[];conf_rows=[];split_rows=[];month_rows=[];coef_rows=[];kept=None
    others=[m for m in ('URL','URL+POP','HTML','TEXT','TECH','IMAGE','FUSION_MEAN','FUSION_EARLY','FUSION_STACK_NOTEXT') if m!='IMAGE' or emb is not None]

    def describe(protocol,split):
        for role in ('train','val','test'):
            part=df[split==role]
            split_rows.append(dict(protocol=protocol,role=role,n=len(part),phishing=int(part.label.sum()),benign=int((part.label==0).sum()),
                sources=';'.join(f'{k}={v}' for k,v in part.source_name.value_counts().items())))

    # P1 : groupé aléatoire, plusieurs graines.
    from threadpoolctl import threadpool_limits
    threadpool_limits(2)
    for seed in seeds:
        split=grouped_split(df,(.7,.15,.15),seed);describe(f'P1_groupe_seed{seed}',split)
        log.info('P1 graine %d',seed);run=fit_protocol(df,emb,cols,split,seed,3 if seed==seeds[0] else 2)
        rows,common=evaluate(df,run,'P1_groupe',seed);metric_rows+=rows
        if seed==seeds[0]:
            kept=run;boot_rows+=[dict(protocol='P1_groupe',**r) for r in bootstrap_ap(df,run,common,'FUSION_STACK',others,bootstrap_reps,seed)]
            conf_rows+=[dict(protocol='P1_groupe',**r) for r in conformal(df,run,'FUSION_STACK')]
            te=run['idx']['test'];months=df.date.iloc[te].dt.strftime('%Y-%m').fillna('unknown').to_numpy();y=df.label.to_numpy()[te]
            for model in ('URL','TEXT','TECH','IMAGE','FUSION_STACK','FUSION_MEAN'):
                if model not in run['scores']['test']:continue
                t=best_threshold(df.label.to_numpy()[run['idx']['val']],run['scores']['val'][model])
                for month in sorted(set(months)):
                    m=months==month;month_rows.append(dict(protocol='P1_groupe',model=model,month=month,**metrics(y[m],run['scores']['test'][model][m],t)))
            head,names=run['fitted']['FUSION_STACK'];coef=head[-1].coef_[0]
            coef_rows+=[dict(variable=n,coefficient=float(c)) for n,c in zip(meta_names(names),coef)]
        pd.DataFrame(metric_rows).to_csv(out/'metrics_all.csv',index=False)

    # P2 : temporel. Entraînement/validation avant la coupure, test après, groupés et purgés.
    cut=pd.Timestamp(cutoff,tz='UTC');before=(df.date<cut).to_numpy();after=(df.date>=cut).to_numpy()
    split=grouped_split(df,(.85,.15),seeds[0],('train','val'),before)
    seen=set(df.group[before]);test=after&~df.group.isin(seen).to_numpy();split[test]='test'
    describe('P2_temporel',split);log.info('P2 temporel : %d test',int(test.sum()))
    if test.sum()>50 and len(set(df.label[test]))==2:
        run=fit_protocol(df,emb,cols,split,seeds[0],3,allow_popularity=False);rows,common=evaluate(df,run,'P2_temporel',seeds[0]);metric_rows+=rows
        boot_rows+=[dict(protocol='P2_temporel',**r) for r in bootstrap_ap(df,run,common,'FUSION_STACK',[m for m in others if m in run['scores']['test']],bootstrap_reps,seeds[0])]
        conf_rows+=[dict(protocol='P2_temporel',**r) for r in conformal(df,run,'FUSION_STACK')]
    else:log.info('P2 infaisable : test trop petit ou une seule classe')

    # P3 : leave-one-source-out (une source entière absente de l'entraînement).
    for source in sorted(df.source_name.dropna().unique()):
        held=(df.source_name==source).to_numpy();split=grouped_split(df,(.85,.15),seeds[0],('train','val'),~held)
        seen=set(df.group[~held]);test=held&~df.group.isin(seen).to_numpy();split[test]='test'
        describe(f'P3_sans_{source}',split)
        if test.sum()<20:continue
        log.info('P3 sans %s',source);run=fit_protocol(df,emb,cols,split,seeds[0],2)
        rows,_=evaluate(df,run,f'P3_sans_{source}',seeds[0]);metric_rows+=[r for r in rows if r['cohort']=='test_disponible']
        pd.DataFrame(metric_rows).to_csv(out/'metrics_all.csv',index=False)

    pd.DataFrame(metric_rows).to_csv(out/'metrics_all.csv',index=False)
    pd.DataFrame(boot_rows).to_csv(out/'bootstrap_ap_differences.csv',index=False)
    pd.DataFrame(conf_rows).to_csv(out/'conformal_abstention.csv',index=False)
    pd.DataFrame(split_rows).to_csv(out/'splits.csv',index=False)
    pd.DataFrame(month_rows).to_csv(out/'metrics_by_month.csv',index=False)
    pd.DataFrame(coef_rows).to_csv(out/'fusion_stack_weights.csv',index=False)
    importance(df,emb,cols,kept,out)
    if sanity_file is not None:sanity(df,kept,sanity_file,out)
    export_models(df,kept,cols,out)
    figures(df,kept,out)
    write_summary(out)
    return dict(models=len(set(r['model'] for r in metric_rows)),rows=len(metric_rows))


def importance(df,emb,cols,run,out):
    from sklearn.inspection import permutation_importance
    rows=[];va=run['idx']['val'];y=df.label.to_numpy()
    rng=np.random.default_rng(0);sample=va if len(va)<=4000 else rng.choice(va,4000,replace=False)
    for name in ('URL','URL+POP','HTML','TECH'):
        model=run['fitted'][name].model
        if model is None:continue
        feature_names=run['fitted'][name].cols
        ok=sample[df.iloc[sample][AVAIL[name]].to_numpy()>0];X=df.iloc[ok][feature_names].to_numpy(np.float32)
        result=permutation_importance(model,X,y[ok],scoring='average_precision',n_repeats=3,random_state=0,n_jobs=1)
        order=np.argsort(-result.importances_mean)[:25]
        rows+=[dict(model=name,feature=feature_names[i],importance=float(result.importances_mean[i]),std=float(result.importances_std[i])) for i in order]
    pd.DataFrame(rows).to_csv(out/'feature_importance.csv',index=False)


def sanity(df,run,path,out):
    """Batterie de cohérence (URL connues et imitations) avec les modèles URL v2, seuil de validation."""
    from src.v2.features import url_features
    battery=pd.read_csv(path);rows=[];y=df.label.to_numpy();va=run['idx']['val']
    feats=pd.DataFrame([url_features(u)[0] for u in battery.url])
    for name in ('URL','URL+POP'):
        model=run['fitted'][name]
        if model.model is None:continue
        t=best_threshold(y[va],run['scores']['val'][name])
        s=model.model.predict_proba(feats[model.cols].to_numpy(np.float32))[:,1]
        rows+=[dict(model=name,url=u,category=c,expected=e,score=float(v),threshold=t,
                    correct=(v>=t)==(e=='phishing')) for u,c,e,v in zip(battery.url,battery.category,battery.expected,s)]
    frame=pd.DataFrame(rows);frame.to_csv(out/'sanity_urls_v2.csv',index=False)
    if len(frame):
        frame.groupby(['model','category'],sort=False).correct.agg(['size','sum']).rename(
            columns={'size':'n','sum':'correct'}).reset_index().to_csv(out/'sanity_urls_v2_summary.csv',index=False)


def export_models(df,run,cols,out):
    import joblib
    folder=out/'models';folder.mkdir(parents=True,exist_ok=True);y=df.label.to_numpy();va=run['idx']['val']
    thresholds={m:best_threshold(y[va],run['scores']['val'][m]) for m in run['scores']['val']}
    bundle=dict(columns={k:run['fitted'][k].cols for k in ('URL','URL+POP','HTML','TECH')},thresholds=thresholds,
                url=run['fitted']['URL'].model,url_pop=run['fitted']['URL+POP'].model,html=run['fitted']['HTML'].model,
                tech=run['fitted']['TECH'].model,image=run['fitted']['IMAGE'].model if 'IMAGE' in run['fitted'] else None,
                stack_notext=run['fitted']['FUSION_STACK_NOTEXT'],flags=FLAGS,
                note='Modèles tabulaires P1 graine 0. Le modèle TEXT (vocabulaire issu des pages privées) n’est pas exporté.')
    joblib.dump(bundle,folder/'phishark_v2_bundle.joblib',compress=3)
    json.dump(thresholds,open(folder/'thresholds.json','w'),indent=1)


def figures(df,run,out):
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    from sklearn.metrics import precision_recall_curve
    y=df.label.to_numpy()[run['idx']['test']];fig,ax=plt.subplots(figsize=(7,5))
    for model in ('URL','HTML','TEXT','TECH','IMAGE','FUSION_MEAN','FUSION_STACK'):
        s=run['scores']['test'].get(model)
        if s is None:continue
        ok=np.isfinite(s)
        if len(set(y[ok]))<2:continue
        p,r,_=precision_recall_curve(y[ok],s[ok]);ax.plot(r,p,label=f'{model} (AP={average_precision_score(y[ok],s[ok]):.3f})',
            lw=2.5 if model.startswith('FUSION') else 1.2)
    ax.set_xlabel('Rappel');ax.set_ylabel('Précision');ax.set_title('P1 groupé — test (graine 0)');ax.legend(fontsize=8);fig.tight_layout()
    fig.savefig(out/'fig_precision_recall_P1.png',dpi=150);plt.close(fig)


def markdown(frame):
    frame=frame.reset_index() if not isinstance(frame.index,pd.RangeIndex) else frame
    fmt=lambda v:f'{v:.4f}' if isinstance(v,float) else str(v)
    head=[str(c) for c in frame.columns]
    return '\n'.join(['| '+' | '.join(head)+' |','|'+'---|'*len(head)]+['| '+' | '.join(fmt(v) for v in row)+' |' for row in frame.itertuples(index=False)])


def write_summary(out):
    out=Path(out);lines=['# Résultats PhiShark2026 v2 (agrégés)','']
    if (out/'metrics_all.csv').is_file():
        m=pd.read_csv(out/'metrics_all.csv')
        for protocol in sorted(m.protocol.unique()):
            part=m[m.protocol==protocol]
            part=part[part.cohort==('test_commun' if (part.cohort=='test_commun').any() else 'test_disponible')]
            keep=[c for c in ('AP','ROC_AUC','F1','recall','FPR','mean_score','coverage','n') if c in part]
            table=part.groupby('model')[keep].mean()
            if part.seed.nunique()>1:table=table.join(part.groupby('model')[['AP','F1']].std().add_suffix('_std'))
            lines+= [f'## {protocol} ({part.cohort.iloc[0]})','',markdown(table.sort_values(keep[0],ascending=False) if keep else table),'']
    for name,title in (('bootstrap_ap_differences.csv','Différences d’AP (FUSION_STACK − modèle), bootstrap groupé'),
                       ('conformal_abstention.csv','Ensembles conformes : couverture empirique, hypothèses à vérifier'),
                       ('sanity_urls_v2_summary.csv','Batterie de cohérence URL (modèles v2)'),
                       ('fusion_stack_weights.csv','Poids de la fusion apprise'),('rq3_benchmark.csv','RQ3 — temps d’extraction'),
                       ('feature_importance.csv','Importance des caractéristiques (permutation, validation)')):
        if (out/name).is_file():
            frame=pd.read_csv(out/name)
            if name=='feature_importance.csv':frame=frame.groupby('model').head(10)
            lines+= [f'## {title}','',markdown(frame),'']
    for name in ('rq3_spark_status.json','machine.json','status.json'):
        if (out/name).is_file():lines+= [f'## {name}','','```json',(out/name).read_text(encoding='utf-8')[:3000],'```','']
    (out/'RESUME.md').write_text('\n'.join(lines),encoding='utf-8')

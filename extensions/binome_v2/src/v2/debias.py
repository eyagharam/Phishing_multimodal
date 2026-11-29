"""PhiShark2026 v2.1 — réduction du biais de source, TEXT exportable et conformité par classe.

Ce module n'altère aucun fichier source du bundle v2 scellé (features.py, modeling.py, vision.py,
url_guard.py) : il réutilise leurs fonctions et ajoute :

* une sonde de source : pour chaque caractéristique tabulaire, information mutuelle normalisée entre
  sa valeur (discrétisée) et la source de collecte AU SEIN d'une même classe, calculée sur les seules
  lignes d'entraînement du protocole. Une caractéristique qui distingue deux sources bénignes ne
  renseigne pas sur le phishing : elle signe la collecte. Celles dont le score atteint TAU sont retirées ;
* un rééquilibrage : chaque couple (classe, source) reçoit le même poids total dans sa classe ;
* un TEXT exportable : vocabulaire limité aux termes présents dans au moins MIN_TEXT_GROUPS familles
  de sites distinctes (aucun terme propre à une page ou à une personne) ;
* une prédiction conforme de Mondrian (par classe), calibrée au niveau des groupes sur la partition
  « cal » indépendante.

Règle de service annoncée avant toute mesure : le variant débiaisé est servi si son AP de VALIDATION
(P1, graine 0, FUSION_STACK) n'est pas inférieure de plus de 0,01 à celle de BASE ; sinon BASE.
Les tests P2/P3 ne servent jamais à choisir.
"""
import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score,normalized_mutual_info_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.v2 import modeling as M

log=logging.getLogger('pack')
TAU=0.10
MIN_TEXT_GROUPS=50
MIN_KEEP=5
VARIANTS=('BASE','REWEIGHT','DEBIAS_REWEIGHT')
TOKEN=r'(?u)\b[^\W\d_]{2,}\b'


# ----------------------------------------------------------------------------- sonde de source
def _discrete(values,bins=10):
    """Discrétisation par quantiles ; les valeurs manquantes forment leur propre modalité."""
    out=np.full(len(values),-1,np.int64);ok=np.isfinite(values)
    if ok.sum()>1 and np.unique(values[ok]).size>1:
        edges=np.unique(np.quantile(values[ok],np.linspace(0,1,bins+1)[1:-1]))
        out[ok]=np.searchsorted(edges,values[ok],side='right')
    return out


def source_probe(df,columns,idx):
    """NMI(caractéristique ; source | classe) sur les lignes idx. Retourne un DataFrame trié."""
    rows=[]
    part=df.iloc[idx]
    for column in columns:
        values=part[column].to_numpy(np.float64);row={'feature':column}
        for label,name in ((0,'nmi_benign'),(1,'nmi_phishing')):
            mask=(part.label==label).to_numpy()
            sources=part.source_name.to_numpy()[mask]
            row[name]=float(normalized_mutual_info_score(sources,_discrete(values[mask]))) if len(set(sources))>1 else np.nan
        row['source_score']=np.nanmax([row['nmi_benign'],row['nmi_phishing']]) if np.isfinite([row['nmi_benign'],row['nmi_phishing']]).any() else 0.
        rows.append(row)
    return pd.DataFrame(rows).sort_values('source_score',ascending=False).reset_index(drop=True)


def debiased_columns(cols,probe,tau=TAU):
    """Retire les caractéristiques de score >= tau, en gardant au moins MIN_KEEP colonnes par modalité."""
    score=dict(zip(probe.feature,probe.source_score));out={};dropped=[]
    for name,columns in cols.items():
        keep=[c for c in columns if score.get(c,0.)<tau]
        if len(keep)<min(MIN_KEEP,len(columns)):
            least=set(sorted(columns,key=lambda c:score.get(c,0.))[:min(MIN_KEEP,len(columns))])
            keep=[c for c in columns if c in least]
        out[name]=keep;dropped+=[c for c in columns if c not in keep]
    return out,sorted(set(dropped))


def source_weights(df,idx):
    """Poids égaux par (classe, source) à l'intérieur de chaque classe ; moyenne 1."""
    part=df.iloc[idx][['label','source_name']].fillna({'source_name':'inconnue'})
    cell=part.groupby(['label','source_name']).label.transform('size').to_numpy(float)
    per_class=part.groupby('label').source_name.transform('nunique').to_numpy(float)
    class_size=part.groupby('label').label.transform('size').to_numpy(float)
    w=class_size/(per_class*cell);return w/w.mean()


# ----------------------------------------------------------------------------- TEXT exportable
def public_text_vectorizer(df,idx,min_groups=None):
    """TF-IDF dont le vocabulaire ne garde que les termes présents dans >= min_groups familles distinctes."""
    min_groups=MIN_TEXT_GROUPS if min_groups is None else min_groups
    idx=idx[df.avail__html.iloc[idx].to_numpy()>0]
    if len(idx)==0:return None
    base=TfidfVectorizer(max_features=100000,ngram_range=(1,2),min_df=3,sublinear_tf=True,token_pattern=TOKEN,dtype=np.float32)
    X=base.fit_transform(df.doc.iloc[idx]);X.data[:]=1
    groups=pd.factorize(df.group.iloc[idx])[0]
    G=sparse.csr_matrix((np.ones(len(groups)),(groups,np.arange(len(groups)))),shape=(groups.max()+1,len(groups)))
    presence=(G@X);presence.data[:]=1;group_df=np.asarray(presence.sum(axis=0)).ravel()
    terms=np.array(base.get_feature_names_out())[group_df>=min_groups]
    if terms.size==0:return None
    vectorizer=TfidfVectorizer(vocabulary=list(terms),ngram_range=(1,2),sublinear_tf=True,token_pattern=TOKEN,dtype=np.float32)
    vectorizer.fit(df.doc.iloc[idx]);return vectorizer


class WModality(M.Modality):
    """Modality avec poids d'échantillon et vocabulaire TEXT propre."""
    def __init__(self,name,cols,seed,tfidf=None,emb=None,weights=None,vectorizer=None):
        super().__init__(name,cols,seed,tfidf,emb);self.weights=weights;self.vectorizer=vectorizer

    def fit(self,df,idx):
        idx=idx[df.iloc[idx][M.AVAIL[self.name]].to_numpy()>0]
        y=df.label.to_numpy()[idx]
        if self.name=='TECH':
            block=df.iloc[idx][self.cols]
            self.cols=[c for c in self.cols if block[c].notna().mean()>=.01 and block[c].nunique(dropna=True)>1]
            if not self.cols:self.model=None;return self
        if len(idx)<20 or len(set(y))<2 or (self.name=='TEXT' and self.tfidf is None):self.model=None;return self
        w=None if self.weights is None else self.weights(idx)
        if self.name=='TEXT':
            self.model=LogisticRegression(C=4,max_iter=2000,class_weight='balanced',solver='liblinear');self.model.fit(self.X(df,idx),y,sample_weight=w)
        elif self.name=='IMAGE':
            self.model=make_pipeline(StandardScaler(),LogisticRegression(C=.5,max_iter=3000,class_weight='balanced'))
            self.model.fit(self.X(df,idx),y,logisticregression__sample_weight=w)
        else:
            self.model=M.gbm(self.seed);self.model.fit(self.X(df,idx),y,sample_weight=w)
        return self


# ----------------------------------------------------------------------------- protocole v2.1
def fit_protocol_v21(df,emb,cols,split,seed,folds,variant,allow_popularity=True,tau=TAU):
    tr=np.flatnonzero(split=='train');te=np.flatnonzero(split=='test')
    roles=M.grouped_split(df,(.5,.5),seed+101,('val','cal'),split=='val')
    va=np.flatnonzero(roles=='val');cal=np.flatnonzero(roles=='cal')
    if len(va)==0 or len(cal)==0 or df.label.iloc[tr].nunique()<2 or df.label.iloc[va].nunique()<2:
        raise ValueError('NOT_FEASIBLE: training and threshold validation need both classes; independent calibration must be nonempty')
    dropped=[];probe=None;cols=dict(cols)
    if variant.startswith('DEBIAS'):
        tab=sorted(set(cols['URL+POP']+cols['HTML']+cols['TECH']))
        probe=source_probe(df,tab,tr);cols,dropped=debiased_columns({k:cols[k] for k in ('URL','URL+POP','HTML','TECH')},probe,tau)
    cols['EARLY']=cols['URL']+cols['HTML']+cols['TECH']+[f for f in M.FLAGS if f.startswith('vis__')]
    weight_all=np.ones(len(df))
    reweight=variant in ('REWEIGHT','DEBIAS_REWEIGHT')
    if reweight:weight_all[tr]=source_weights(df,tr)
    weights=(lambda idx:weight_all[idx]) if reweight else None
    available=[m for m in M.UNIMODAL if not (m=='IMAGE' and emb is None) and (allow_popularity or m!='URL+POP')]

    def text_matrix(idx_fit):
        vec=public_text_vectorizer(df,idx_fit)
        return vec,(vec.transform(df.doc) if vec is not None else None)

    oof={m:np.full(len(tr),np.nan) for m in available};groups=df.group.to_numpy()[tr]
    for a,b in GroupKFold(n_splits=folds).split(tr,groups=groups):
        _,fold_tfidf=text_matrix(tr[a])
        for m in available:
            oof[m][b]=WModality(m,cols.get(m,[]),seed,fold_tfidf,emb,weights).fit(df,tr[a]).predict(df,tr[b])
        del fold_tfidf
    vectorizer,tfidf=text_matrix(tr)
    fitted={m:WModality(m,cols.get(m,[]),seed,tfidf,emb,weights,vectorizer if m=='TEXT' else None).fit(df,tr) for m in available}
    scores={part:{m:fitted[m].predict(df,idx) for m in available} for part,idx in (('val',va),('cal',cal),('test',te))}
    y=df.label.to_numpy()
    for fusion,names in M.STACK_SETS.items():
        if fusion=='FUSION_STACK_POP' and not allow_popularity:continue
        names=[n for n in names if n in available]
        head=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=2000,class_weight='balanced'))
        head.fit(M.meta_matrix(df,tr,oof,names),y[tr],logisticregression__sample_weight=weight_all[tr] if reweight else None)
        for part,idx in (('val',va),('cal',cal),('test',te)):scores[part][fusion]=head.predict_proba(M.meta_matrix(df,idx,scores[part],names))[:,1]
        fitted[fusion]=(head,names)
    for part in ('val','cal','test'):
        stack=np.column_stack([scores[part][m] for m in M.MEAN_SET if m in available])
        with np.errstate(all='ignore'):scores[part]['FUSION_MEAN']=np.nanmean(stack,axis=1)
    extra=[m for m in ('TEXT','IMAGE') if m in available]
    early_columns=[c for c in cols['EARLY'] if df.iloc[tr][c].nunique(dropna=True)>1]
    def early_X(idx,src):return np.column_stack([df.iloc[idx][early_columns].to_numpy(np.float32)]+[src[m] for m in extra])
    early=M.gbm(seed).fit(early_X(tr,oof),y[tr],sample_weight=weight_all[tr] if reweight else None);fitted['FUSION_EARLY']=early
    for part,idx in (('val',va),('cal',cal),('test',te)):scores[part]['FUSION_EARLY']=early.predict_proba(early_X(idx,scores[part]))[:,1]
    return dict(scores=scores,fitted=fitted,idx=dict(train=tr,val=va,cal=cal,test=te),vectorizer=vectorizer,
                early_columns=early_columns,dropped=dropped,probe=probe,cols=cols,variant=variant)


# ----------------------------------------------------------------------------- conformité de Mondrian
def mondrian(df,run,model,alphas=(.05,.10)):
    """Quantiles par classe sur les maxima de non-conformité par groupe (partition cal indépendante)."""
    y=df.label.to_numpy();cal=run['idx']['cal'];te=run['idx']['test']
    sc=run['scores']['cal'][model];st=run['scores']['test'][model];yt=y[te];rows=[];quantiles={}
    for alpha in alphas:
        q={}
        for label in (0,1):
            mask=y[cal]==label;s=sc[mask] if label==1 else 1-sc[mask]
            frame=pd.DataFrame({'group':df.group.iloc[cal[mask]].to_numpy(),'nc':1-s}).dropna()
            g=np.sort(frame.groupby('group').nc.max().to_numpy());n=len(g);rank=int(np.ceil((n+1)*(1-alpha)))
            q[label]=float(g[rank-1]) if n and rank<=n else float('inf')
        in1=(1-st)<=q[1];in0=st<=q[0];decided=in1^in0;pred=np.where(in1&~in0,1,0)
        for label in (0,1):
            m=yt==label;covered=(in1 if label==1 else in0)[m]
            rows.append(dict(model=model,alpha=alpha,classe=label,n=int(m.sum()),coverage=float(covered.mean()) if m.any() else np.nan,
                             target=1-alpha,quantile=q[label]))
        rows.append(dict(model=model,alpha=alpha,classe='toutes',n=len(st),coverage=float(np.where(yt==1,in1,in0).mean()),target=1-alpha,
                         decided_fraction=float(decided.mean()),error_when_decided=float((pred[decided]!=yt[decided]).mean()) if decided.any() else np.nan,
                         empty_sets=int((~in0&~in1).sum()),quantile=np.nan))
        quantiles[str(alpha)]=q
    return rows,quantiles


# ----------------------------------------------------------------------------- comparaison appariée
def paired_ap(df,run_a,run_b,model,reps=200,seed=0):
    """AP(b) − AP(a) sur les lignes de test communes, bootstrap par groupes."""
    te=run_a['idx']['test']
    if not np.array_equal(te,run_b['idx']['test']):return None
    a=run_a['scores']['test'].get(model);b=run_b['scores']['test'].get(model)
    if a is None or b is None:return None
    ok=np.isfinite(a)&np.isfinite(b);y=df.label.to_numpy()[te][ok];a=a[ok];b=b[ok]
    if len(set(y))<2:return None
    groups=pd.factorize(df.group.to_numpy()[te][ok])[0];members=[np.flatnonzero(groups==g) for g in range(groups.max()+1)]
    rng=np.random.default_rng(seed);draws=[]
    for _ in range(reps):
        pick=np.concatenate([members[g] for g in rng.integers(0,len(members),len(members))])
        if len(set(y[pick]))==2:draws.append(average_precision_score(y[pick],b[pick])-average_precision_score(y[pick],a[pick]))
    return dict(model=model,AP_difference=average_precision_score(y,b)-average_precision_score(y,a),
                lower95=float(np.quantile(draws,.025)),upper95=float(np.quantile(draws,.975)),replicates=len(draws),n=int(len(y)))

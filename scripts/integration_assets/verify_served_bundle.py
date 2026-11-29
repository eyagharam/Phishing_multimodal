"""Recompute saved P1 test metrics from exactly the heads exported for serving."""
from pathlib import Path
import argparse,hashlib,json,os,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
def main():
    from src.v2.modeling import grouped_split,prepare,meta_matrix,metrics
    from src.v2.inference import V2Engine
    from threadpoolctl import threadpool_limits
    threadpool_limits(2)
    parser=argparse.ArgumentParser();parser.add_argument('--phase',choices=['smoke','full'],default='full');args=parser.parse_args()
    work=ROOT/'data/processed'/('full_binome' if args.phase=='full' else 'smoke_binome')
    out=ROOT/'resultats_a_renvoyer/v2' if args.phase=='full' else ROOT/'resultats_smoke_binome'
    os.environ['PHISHARK_V2_BUNDLE']=str(out/'models/phishark_v2_bundle.joblib')
    frame=pd.read_parquet(work/'features.parquet');roles=grouped_split(frame,(.7,.15,.15),0)
    frame=frame.loc[roles=='test'].reset_index(drop=True);wanted=set(frame.scan_id);parts=[]
    for file in sorted((work/'clip').glob('clip_*.npz')):
        with np.load(file) as part:
            keep=np.array([scan in wanted for scan in part['ids']])
            if keep.any():parts.append({k:part[k][keep].copy() for k in ['ids','emb','brand','generic']})
    clip={k:np.concatenate([part[k] for part in parts]) for k in ['ids','emb','brand','generic']}
    clip['emb']=clip['emb'].astype(np.float32);clip['brand']=clip['brand'].astype(np.float32)
    frame,emb,_=prepare(frame,clip);bundle=V2Engine(use_clip=False).bundle;scores={}
    for name,key,flag in [('URL','url','avail__url'),('URL+POP','url_pop','avail__url'),('HTML','html','avail__html'),('TECH','tech','avail__tech')]:
        available=frame[flag].gt(0).to_numpy();score=np.full(len(frame),np.nan)
        score[available]=bundle[key].predict_proba(frame.loc[available,bundle['columns'][name]].to_numpy(np.float32))[:,1];scores[name]=score
    available=frame['avail__clip'].gt(0).to_numpy();score=np.full(len(frame),np.nan)
    score[available]=bundle['image'].predict_proba(emb[available])[:,1];scores['IMAGE']=score
    head,names=bundle['stack_notext'];scores['FUSION_STACK_NOTEXT']=head.predict_proba(meta_matrix(frame,np.arange(len(frame)),scores,names))[:,1]
    common=frame[['avail__url','avail__html','avail__tech','avail__clip']].gt(0).all(axis=1).to_numpy()
    saved=pd.read_csv(out/'metrics_all.csv');saved=saved.loc[saved.protocol.eq('P1_groupe')&saved.seed.eq(0)]
    rows=[];errors=[]
    for model,values in scores.items():
        for cohort,keep in [('test_disponible',np.ones(len(frame),bool)),('test_commun',common)]:
            point=metrics(frame.label.to_numpy()[keep],values[keep],bundle['thresholds'][model])
            expected=saved.loc[saved.model.eq(model)&saved.cohort.eq(cohort)].iloc[0]
            for key in ['n','threshold','TP','FP','FN','TN','precision','recall','FPR','FNR','F1','AP','ROC_AUC','mean_score']:
                difference=abs(float(point[key])-float(expected[key]));errors.append(difference)
                if not np.isclose(point[key],expected[key],atol=1e-10,rtol=0,equal_nan=True):raise RuntimeError('Served bundle differs from evaluated P1: '+model+' / '+cohort+' / '+key)
            rows.append(dict(model=model,cohort=cohort,**point))
    pd.DataFrame(rows).to_csv(out/'served_bundle_metrics.csv',index=False)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from sklearn.metrics import precision_recall_curve,roc_curve,average_precision_score
    labels={'URL':'URL','URL+POP':'URL + popularité','HTML':'HTML','TECH':'Technique','IMAGE':'Image CLIP','FUSION_STACK_NOTEXT':'Stacking 4 modalités'}
    y=frame.label.to_numpy()[common];figure,axes=plt.subplots(1,2,figsize=(8.5,5));handles=[]
    for model,values in scores.items():
        values=values[common];precision,recall,_=precision_recall_curve(y,values);fpr,tpr,_=roc_curve(y,values)
        line,=axes[0].plot(recall,precision,label=labels[model]+f' (AP={average_precision_score(y,values):.3f})');handles.append(line)
        axes[1].plot(fpr,tpr,color=line.get_color())
    axes[0].axhline(y.mean(),color='0.5',linestyle=':',linewidth=1)
    axes[1].plot([0,1],[0,1],color='0.5',linestyle=':',linewidth=1)
    axes[0].set(xlabel='Rappel',ylabel='Précision',title='Précision-rappel')
    axes[1].set(xlabel='FPR',ylabel='Rappel',title='ROC')
    for axis in axes:axis.set_xlim(0,1);axis.set_ylim(0,1.02);axis.grid(alpha=.2)
    figure.suptitle(f'P1 graine 0 : six têtes exportées, même cohorte de {len(y)} scans')
    figure.legend(handles=handles,loc='lower center',ncol=3,fontsize=9)
    figure.tight_layout(rect=[0,.16,1,.94]);plot=out/'fig_served_bundle_common.png';figure.savefig(plot,dpi=160);plt.close(figure)
    manifest=json.loads((out/'models/bundle_manifest.json').read_text(encoding='utf8'))
    proof=dict(status='PASS_SERVED_BUNDLE_MATCHES_P1',phase=args.phase,test_rows=len(frame),exported_heads=len(scores),cohort_comparisons=len(rows),max_metric_difference=max(errors),
        bundle_sha256=manifest['bundle_sha256'],inference_adapter_sha256=manifest.get('inference_adapter_sha256'),
        metrics_sha256=hashlib.sha256((out/'metrics_all.csv').read_bytes()).hexdigest(),individual_identifiers_exported=False)
    proof['common_plot_sha256']=hashlib.sha256(plot.read_bytes()).hexdigest()
    (out/'served_bundle_verification.json').write_text(json.dumps(proof,indent=2),encoding='utf8');print(json.dumps(proof))
if __name__=='__main__':main()

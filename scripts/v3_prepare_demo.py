"""Prepare and time two real local captures for a two-minute offline demonstration."""
from pathlib import Path
import sys,json,shutil,time,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from src.v2_inference import V2InferenceEngine

def main():
    state=json.loads((ROOT/'reports/v2/active_experiment.json').read_text(encoding='utf8'));out=ROOT/state['root']
    frame=pd.read_parquet(out/'audit_metadata.parquet').set_index('scan_id');pred=pd.read_parquet(out/'internal_v2_predictions.parquet')
    original=pd.read_parquet(ROOT/'data/splits/77162f55317be0844ec3/manifest.parquet');ids=set(original.loc[original.split.eq('test'),'scan_id'])
    order=json.loads((out/'encoded_row_order.json').read_text());masks=np.load(out/'modality_masks.npy')
    available={scan for scan,mask in zip(order,masks) if mask.sum()==4};pred=pred.loc[pred.scan_id.isin(ids&available)]
    engine=V2InferenceEngine();threshold=engine.frozen['internal_policies']['M2']['thresholds']['max_f1']
    folder=ROOT/'artifacts/v3/demo';folder.mkdir(exist_ok=True);records=[]
    for label,name in [(0,'benign'),(1,'phishing')]:
        row=pred.loc[pred.label_id.eq(label)&pred.M2.ge(threshold).eq(bool(label))].sort_values('scan_id').iloc[0]
        source=ROOT/'data/raw'/frame.loc[row.scan_id,'archive_filename'];target=folder/(name+'.zip')
        if not target.exists():shutil.copy2(source,target)
        assert hashlib.sha256(target.read_bytes()).digest()==hashlib.sha256(source.read_bytes()).digest()
        start=time.perf_counter();actual=engine.predict_archive(target,include_combinations=True);seconds=time.perf_counter()-start
        error=max(abs(item['score']-row[model]) for model,item in {**actual['models'],**actual['combinations']}.items())
        assert error<1e-5
        records.append(dict(example=name,label_id=label,models=actual['models'],combinations=actual['combinations'],inference_seconds=seconds,
            max_parity_error=error,archive_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),modalities_present=actual['modalities_present'],
            scope='Historical illustration chosen after evaluation; not independent validation'))
    (ROOT/'reports/v3/demo_verified_results.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
    guide='''# Démonstration technique — deux minutes incluses dans les quinze minutes

Les deux ZIP sont des captures réelles conservées dans `artifacts/v3/demo/benign.zip` et `artifacts/v3/demo/phishing.zip`. Leurs empreintes et la parité des 28 sorties sont vérifiées. Ils sont choisis pour illustrer un résultat connu, pas pour constituer une évaluation indépendante. Ils restent privés et ne sont pas poussés dans Git.

Avant l’oral : lancer `LANCER_INTERFACE.ps1` dans my_env, ouvrir http://127.0.0.1:8502, sélectionner V2, activer les combinaisons et précharger les modèles. Garder le HTML autonome ouvert comme secours. Ne lancer aucun entraînement et ne visiter aucune URL.

| Temps | Action | Message à dire |
|---|---|---|
| 0–20 s | Montrer la version et les modalités | Les modèles et seuils sont figés ; l’analyse reste locale. |
| 20–65 s | Charger benign.zip et analyser | Les quatre branches produisent des scores ; M1 moyenne et M2 utilise les embeddings. Montrtrer score, seuil et label historique distinct de la prédiction. |
| 65–95 s | Charger phishing.zip et afficher les combinaisons | Il s’agit des mêmes encodeurs, avec des paires et triplets différents ; ces exemples ne prouvent pas la généralisation. |
| 95–120 s | Montrer le cas Facebook et la limite | Facebook reste un faux positif. La conformité du logiciel ne garantit pas la justesse du modèle ; l’URL seule n’est pas un verdict de sécurité. |

Secours : si la navigation ralentit, montrer les tableaux du HTML autonome et les résultats de `demo_verified_results.json`. Dire explicitement qu’il s’agit de résultats enregistrés, sans simuler un calcul en direct. La durée réelle de navigation dépend de l’orateur et de la machine ; répéter une fois avec un chronomètre avant la soutenance.
'''
    (ROOT/'reports/v3/DEMONSTRATION_2_MINUTES.md').write_text(guide.replace('Montrtrer','Montrer'),encoding='utf8')
    print('REAL_DEMO_VERIFIED',[(r['example'],r['inference_seconds'],r['max_parity_error']) for r in records])

if __name__=='__main__':main()

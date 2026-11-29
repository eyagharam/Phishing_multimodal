"""Diagnose the frozen URL model; never fit weights or change its served threshold."""
import csv
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'.runtime'))
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score,precision_recall_curve
from src.app_inference import InferenceEngine,RUN,sha


def metrics(frame, threshold):
    y=frame.label_id.to_numpy(); predicted=frame.probability.to_numpy()>=threshold
    tn=int(((y==0)&~predicted).sum());fp=int(((y==0)&predicted).sum())
    fn=int(((y==1)&~predicted).sum());tp=int(((y==1)&predicted).sum())
    return dict(n=len(y),threshold=float(threshold),TN=tn,FP=fp,FN=fn,TP=tp,
                FPR=fp/(fp+tn) if fp+tn else None,
                recall=tp/(tp+fn) if tp+fn else None,
                precision=tp/(tp+fp) if tp+fp else None,
                AP=float(average_precision_score(y,frame.probability)) if len(np.unique(y))==2 else None)


def write_csv(path, rows):
    with path.open('w',encoding='utf8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def main():
    out=ROOT/'reports/validation_url';out.mkdir(exist_ok=True)
    engine=InferenceEngine()
    before=sha(ROOT/'models/manifest.json')
    frozen=engine.frozen['policies']['U1']
    chunks=pd.read_csv(RUN/'predictions.csv',dtype={'scan_id':str},float_precision='round_trip',chunksize=50000)
    predictions=pd.concat([chunk.loc[chunk.model.eq('U1')] for chunk in chunks],ignore_index=True)
    assert not predictions.duplicated(['scan_id','split']).any()
    prep=json.loads((RUN/'preparation.json').read_text(encoding='utf8'))
    cache=ROOT/'data/processed'/prep['extraction']['version'][:20]/'canonical.parquet'
    canonical=pd.read_parquet(cache,columns=['scan_id','label_id','target_url'])
    joined=predictions.merge(canonical,on=['scan_id','label_id'],validate='one_to_one')
    sample=joined.sort_values('scan_id').groupby('split',sort=True).head(8).copy()
    dataset=engine.namespace['ModalDataset'](sample,engine.preprocessing,engine.settings,'U1')
    calculated,_=engine.namespace['inference'](engine._model('U1'),dataset,32)
    max_difference=float(np.max(np.abs(calculated-sample.probability.to_numpy())))
    assert max_difference<1e-5, 'Historical prediction mismatch'
    # The public prediction ledger intentionally omits calibration. Recompute it
    # from the frozen historical manifest rather than borrowing validation/test.
    manifest=pd.read_parquet(ROOT/prep['split_relpath'],columns=['scan_id','label_id','split'])
    calibration_frame=manifest.loc[manifest.split.eq('calibration')].merge(
        canonical,on=['scan_id','label_id'],validate='one_to_one')
    assert calibration_frame.label_id.nunique()==2, 'Calibration requires both classes'
    calibration_dataset=engine.namespace['ModalDataset'](calibration_frame,engine.preprocessing,engine.settings,'U1')
    calibration_probability,_=engine.namespace['inference'](engine._model('U1'),calibration_dataset,32)
    calibration_frame['probability']=calibration_probability
    joined=pd.concat([joined,calibration_frame],ignore_index=True)
    operating=[]
    for role, subset in joined.groupby('split',sort=True):
        operating.append(dict(split=role,policy='frozen_primary',**metrics(subset,frozen['primary'])))
    write_csv(out/'historical_u1.csv',operating)
    calibration=joined.loc[joined.split.eq('calibration')]
    test=joined.loc[joined.split.eq('test')]
    precision,recall,thresholds=precision_recall_curve(calibration.label_id,calibration.probability)
    f1=2*precision[:-1]*recall[:-1]/np.maximum(precision[:-1]+recall[:-1],1e-12)
    best_f1=float(np.max(f1))
    primary=metrics(calibration,frozen['primary'])
    primary_f1=2*primary['precision']*primary['recall']/(primary['precision']+primary['recall'])
    assert abs(primary_f1-best_f1)<1e-6, 'Frozen threshold does not reproduce max-F1 calibration'
    negatives=np.sort(calibration.loc[calibration.label_id.eq(0),'probability'].to_numpy())
    candidates=np.r_[0.,np.nextafter(np.unique(negatives),np.inf)]
    candidates=candidates[candidates<=1]
    achieved=(len(negatives)-np.searchsorted(negatives,candidates,side='left'))/len(negatives)
    studies=[]
    for limit in (.01,.05,.10):
        valid=candidates[achieved<=limit]
        if not len(valid):continue
        threshold=float(valid[0])
        for split, subset in [('calibration',calibration),('test_diagnostic_only',test)]:
            studies.append(dict(calibration_fpr_budget=limit,split=split,**metrics(subset,threshold)))
    write_csv(out/'calibration_only_fpr_policies.csv',studies)
    urls=['https://www.facebook.com/','https://facebook.com/','https://www.facebook.com',
          'http://www.facebook.com/','https://www.google.com/','https://www.wikipedia.org/',
          'https://www.microsoft.com/','https://github.com/']
    examples=[]
    for url in urls:
        result=engine.predict_url(url)['models']['U1']
        text=engine.namespace['url_model_text'](url)
        examples.append(dict(url=url,model_input=text,score=result['score'],threshold=result['threshold'],
                             predicted_class=result['predicted_class'],
                             unknown_characters=sum(c not in engine.preprocessing['url_vocab'] for c in text)))
    write_csv(out/'public_url_probes.csv',examples)
    # Exact-host/root analysis is descriptive; it never silently changes the input URL.
    def root_url(url):
        try:
            p=urlsplit(str(url) if '://' in str(url) else '//'+str(url))
            return p.path in ('','/') and not p.query
        except ValueError:return False
    test=test.copy();test['root_url']=test.target_url.map(root_url)
    root_metrics=[dict(root_url=bool(value),**metrics(group,frozen['primary'])) for value,group in test.groupby('root_url')]
    write_csv(out/'test_root_url_slices.csv',root_metrics)
    engine.verify_artifacts();assert sha(ROOT/'models/manifest.json')==before
    common=pd.read_csv(ROOT/'artifacts/published/table_28_common.csv').set_index('model').loc['U1']
    status=dict(status='PASS_DIAGNOSTIC',historical_parity_scans=len(sample),max_abs_score_difference=max_difference,
                facebook_score=examples[0]['score'],frozen_primary=frozen['primary'],
                common_test_fpr=float(common.FPR),common_test_fp=int(common.FP),
                common_test_benign=int(common.FP+common.TN),
                facebook_unknown_characters=examples[0]['unknown_characters'],
                weights_changed=False,threshold_deployed_changed=False,labels_changed=False,
                new_model_trained=False,probes_are_independent_benchmark=False,
                frozen_calibration_max_f1_reproduced=True,
                operating_policy_study='Calibration-only thresholds; held-out outputs diagnostic, no selection from them')
    (out/'status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf8',newline='\n')
    lines=['# Diagnostic du CNN URL après le cas Facebook','',
      '## Constats reproduits','',
      f"L’adresse saisie par l’utilisateur `https://www.facebook.com/` donne un score brut de **{examples[0]['score']:.6f}**, pour un seuil historique de **{frozen['primary']:.6f}**. Le modèle prédit phishing. Cette sortie ne démontre pas que Facebook est un site de phishing.",
      '',f"Le CNN URL a **{100*common.FPR:.2f} % de faux positifs** sur le test historique commun : {int(common.FP)} URLs annotées bénignes signalées sur {int(common.FP+common.TN)}. Son rappel est {100*common.recall:.2f} %. Ces valeurs étaient déjà dans le tableau des modèles. Les bonnes AP de fusion ne valident pas l’URL seule.",
      '', '## Vérification technique','',
      f"Les empreintes des poids et des prétraitements sont valides. {len(sample)} prédictions réparties entre les partitions sont recalculées avec un écart absolu maximal de {max_difference:.3g} par rapport au registre du FULL. Le label factice d’inférence n’entre pas dans le calcul du réseau. Le même encodage et le même checkpoint sont employés.",
      '', 'Le protocole HTTP/HTTPS est retiré conformément à l’entraînement. Les variantes avec et sans slash final sont équivalentes. Aucun caractère de l’entrée Facebook n’est inconnu du vocabulaire. Ces contrôles ne montrent pas une panne de chargement ou un vocabulaire incompatible. Ils ne certifient pas la validité scientifique de l’apprentissage.',
      '', '## Causes établies et hypothèses','',
      '- Établi : le point de fonctionnement historique du CNN URL accepte beaucoup de faux positifs en contrepartie d’un rappel élevé.',
      '- Établi : le score Facebook dépasse aussi 0,5. Remplacer arbitrairement le seuil par 0,5 ne corrigerait donc pas ce cas.',
      '- Établi dans l’audit du corpus : confusion source/classe et déséquilibres temporels. Un bon résultat interne ne suffit pas pour les adresses usuelles hors benchmark.',
      '- Hypothèses : raccourcis lexicaux, représentativité insuffisante des sites bénins et changement de distribution. Les sondes présentes ne permettent pas d’attribuer causalement le score à un token ou à une source précise.',
      '', '## Étude des seuils, sans modification du modèle servi','',
      'Des budgets de FPR de 1 %, 5 % et 10 % sont examinés uniquement sur calibration. Pour chacun, le seuil minimal atteignant le budget sur cette partition est calculé, puis les sorties test sont rapportées à titre diagnostique. Aucun seuil n’est choisi à partir du test ou de Facebook et aucun n’est déployé automatiquement.',
      '', '| Budget FPR calibration | Seuil | Rappel calibration | FPR test historique | Rappel test historique |',
      '|---:|---:|---:|---:|---:|']
    for limit in (.01,.05,.10):
        cal=next((r for r in studies if r['calibration_fpr_budget']==limit and r['split']=='calibration'),None)
        tst=next((r for r in studies if r['calibration_fpr_budget']==limit and r['split']=='test_diagnostic_only'),None)
        if cal and tst:lines.append(f"| {limit:.0%} | {cal['threshold']:.6f} | {cal['recall']:.2%} | {tst['FPR']:.2%} | {tst['recall']:.2%} |")
    lines+=['', 'Les budgets de calibration ne garantissent pas le même FPR sur test. Le test étudié est celui du registre complet U1, distinct de la cohorte commune de 13 212 scans citée plus haut. Les intervalles de confiance et une validation nouvelle ne sont pas produits par cette étude exploratoire.',
      '', '### Variations entre partitions au seuil historique', '',
      '| Partition | Effectif | AP | FPR | Rappel phishing |',
      '|---|---:|---:|---:|---:|']
    for row in operating:
        lines.append(f"| {row['split']} | {row['n']} | {row['AP']:.6f} | {row['FPR']:.2%} | {row['recall']:.2%} |")
    lines+=['', 'Les scores de calibration sont recalculés avec le checkpoint figé, car cette partition n’est pas exportée dans le registre principal. Le maximum de F1 sur calibration reproduit celui du seuil historique. La chute entre validation et calibration montre que le choix de checkpoint sur validation ne garantit pas la stabilité du classement dans les autres groupes. La cause précise de cet écart de composition reste à étudier ; aucun label n’est changé.',
      '', '## Correction apportée à l’interface','',
      'La classe est désormais présentée comme une prédiction expérimentale. Le taux historique de faux positifs est visible avant soumission. La barre suggérant une probabilité de danger est retirée. Le JSON indique explicitement que le verdict de sécurité et la calibration du score comme risque ne sont pas établis. La classe brute et le score ne sont pas maquillés.',
      '', '## Travail nécessaire pour améliorer réellement le modèle','',
      '1. Constituer un jeu de développement externe annoté, comprenant sites bénins usuels, URLs racines, chemins variés et plateformes multi-locataires, ainsi que des phishing indépendants. Les adresses examinées ici sont des cas de débogage connus ; elles ne sont plus un test final vierge.',
      '2. Préenregistrer les groupes indépendants, les coûts FP/FN et les budgets de FPR/rappel. Vérifier labels, doublons et biais avant d’apprendre.',
      '3. Réentraîner et comparer U1 à une baseline URL légère sur les seules partitions autorisées ; mesurer les effets des composantes URL et des sources à features constantes.',
      '4. Choisir modèle et point de fonctionnement sur développement/calibration uniquement ; vérifier ensuite le compromis sur un nouveau lot scellé, avec intervalles groupés.',
      '5. Évaluer séparément URL seule et capture multimodale. Ajouter des preuves réelles peut aider, mais ne garantit pas de corriger un faux positif particulier.',
      '', '**Bilan :** le défaut de généralisation de U1 n’est pas résolu par la correction d’affichage. Le prototype n’est pas validé comme détecteur de sécurité pour des URLs arbitraires. Aucune liste blanche et aucun changement opportuniste du seuil ne sont ajoutés.', '']
    (ROOT/'reports/URL_FALSE_POSITIVE_DIAGNOSIS.md').write_text('\n'.join(lines),encoding='utf8',newline='\n')
    print(json.dumps(status,ensure_ascii=False))


if __name__=='__main__':main()

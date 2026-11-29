"""Render measured V2 diagnostics and a detailed, numerically sourced report supplement."""
from pathlib import Path
from urllib.parse import urlsplit
import json,sys,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import precision_recall_curve,roc_curve
from v2_audit_prepare import ACTIVE,OUT,PUB,save
from v2_refresh_reports import table


def main():
    assert (OUT/'evaluation_stage.json').exists()
    freeze=json.loads((OUT/'frozen_v2.json').read_text(encoding='utf8'))
    frame=pd.read_parquet(OUT/'audit_metadata.parquet')
    order=json.loads((OUT/'encoded_row_order.json').read_text(encoding='utf8'))
    frame=frame.set_index('scan_id').loc[order].reset_index()
    original=pd.read_parquet(ROOT/'data/splits/77162f55317be0844ec3/manifest.parquet')
    original_test=set(original.loc[original.split.eq('test'),'scan_id'])
    nonempty={}
    for batch in pq.ParquetFile(ROOT/ACTIVE['canonical_cache']).iter_batches(batch_size=128,columns=['scan_id','html_text']):
        d=batch.to_pydict();nonempty.update({s:bool(t) for s,t in zip(d['scan_id'],d['html_text'])})
    features=json.loads((ROOT/'models/preprocess.json').read_text(encoding='utf8'))['features']
    old_complete=frame.target_url.str.len().gt(0)&frame.html_state.isin(['ok','truncated'])&frame.scan_id.map(nonempty)&frame.image_state.eq('ok')&np.isfinite(frame[features].to_numpy(float)).any(axis=1)&frame.scan_id.isin(original_test)
    new_complete=(np.load(OUT/'modality_masks.npy').sum(axis=1)==4)&frame.scan_id.isin(original_test)
    assert not (new_complete&~old_complete).any(),'Matched cohort must be eligible in both versions'
    differences=frame.loc[old_complete&~new_complete]
    cohort=dict(v1_common_n=int(old_complete.sum()),v2_common_n=int(new_complete.sum()),
                removed_states=differences.html_state.value_counts().to_dict(),source='Actual V1 availability rule vs V2 modality masks')
    save(PUB/'matched_cohort_audit.json',cohort)
    name=freeze['selected_standalone_url'];figures=PUB/'figures';figures.mkdir(exist_ok=True)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    files=[]
    def finish(fig,filename):
        fig.tight_layout();path=figures/filename;fig.savefig(path,dpi=165,bbox_inches='tight');plt.close(fig)
        files.append(dict(file=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    fig,axes=plt.subplots(2,2,figsize=(11,8))
    external_frames=[]
    for row,(dataset,filename) in enumerate([('UCI967','external_final_predictions.parquet'),('PhreshPhish','phresh_final_predictions.parquet')]):
        d=pd.read_parquet(OUT/filename);external_frames.append((dataset,d))
        for model,label,color in [('U1_V1','CNN V1','#7c899a'),(name,'URL V2 sélectionnée','#149a91')]:
            precision,recall,_=precision_recall_curve(d.label_id,d[model]);fpr,tpr,_=roc_curve(d.label_id,d[model])
            axes[row,0].plot(recall,precision,label=label,color=color);axes[row,1].plot(fpr,tpr,label=label,color=color)
        axes[row,0].axhline(d.label_id.mean(),ls=':',color='black',label='Prévalence')
        for col in [0,1]:axes[row,col].set(title=dataset+(' · PR' if col==0 else ' · ROC'),xlabel='Rappel' if col==0 else 'FPR',ylabel='Précision' if col==0 else 'TPR',xlim=(0,1),ylim=(0,1));axes[row,col].legend(fontsize=8)
    finish(fig,'v2_external_pr_roc.png')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for ax,(dataset,d) in zip(axes,external_frames):
        for label,colour in [(0,'#149a91'),(1,'#ba6a39')]:
            ax.hist(d.loc[d.label_id.eq(label),name],bins=np.linspace(0,1,31),density=True,alpha=.5,label='Bénin' if label==0 else 'Phishing',color=colour)
        ax.axvline(freeze['external_url_policies'][name]['thresholds']['fpr05'],color='black',ls='--',label='Seuil gelé')
        ax.set(title=dataset,xlabel='Score brut',ylabel='Densité');ax.legend(fontsize=8)
    finish(fig,'v2_external_scores.png')
    hist=pd.read_csv(PUB/'multimodal_historical_metrics.csv');hist=hist.loc[hist.policy.eq('max_f1')].set_index('model')
    fig,axes=plt.subplots(1,3,figsize=(12,3.8))
    for ax,model in zip(axes,['U1','M1','M2']):
        r=hist.loc[model];matrix=np.array([[r.TN,r.FP],[r.FN,r.TP]],int)
        ax.imshow(matrix,cmap='Blues');ax.set(title=f'{model} · seuil {r.threshold:.3f}',xticks=[0,1],yticks=[0,1],xticklabels=['Bénin','Phishing'],yticklabels=['Bénin','Phishing'],xlabel='Prédiction',ylabel='Annotation')
        for (i,j),value in np.ndenumerate(matrix):ax.text(j,i,str(value),ha='center',va='center',color='white' if value>matrix.max()/2 else 'black')
    finish(fig,'v2_historical_confusion.png')
    fig,axes=plt.subplots(2,3,figsize=(12,7))
    for ax,model in zip(axes.flat,['U1','U2','U3','U4','M2','U4_values_mlp']):
        history=pd.read_csv(OUT/'neural'/model/'history.csv')
        for field in history.columns:
            if field.startswith('AP_'):ax.plot(history.epoch,history[field],marker='.',label=field[3:])
        ax.set(title=model,xlabel='Époque',ylabel='AP validation');ax.legend(fontsize=7)
    finish(fig,'v2_learning_curves.png')
    metrics=pd.read_csv(PUB/'external_final_metrics.csv')
    points=metrics.loc[metrics.model.eq(name)]
    fig,axes=plt.subplots(1,2,figsize=(10,4))
    for ax,dataset in zip(axes,['UCI967','PhreshPhish']):
        p=points.loc[points.dataset.eq(dataset)]
        ax.scatter(p.FPR*100,p.recall*100,color='#149a91')
        for r in p.itertuples():ax.annotate(r.policy,(r.FPR*100,r.recall*100),fontsize=8,xytext=(3,4),textcoords='offset points')
        ax.axvline(5,color='gray',ls=':');ax.axhline(90,color='gray',ls=':');ax.set(title=dataset,xlabel='FPR (%)',ylabel='Rappel (%)',ylim=(0,101))
    finish(fig,'v2_threshold_tradeoff.png')
    matched=pd.read_csv(PUB/'v1_v2_matched.csv');selected=metrics.loc[metrics.model.eq(name)&metrics.policy.eq('fpr05')]
    near=json.loads((PUB/'verified_near_family_audit.json').read_text(encoding='utf8'))
    text='''## Démarche, décisions et portée de la V2

Le problème déclencheur est un faux positif réel de la branche URL V1 sur Facebook. La parité technique initiale a exclu une erreur de chargement évidente. Une AP mesure un classement et ne fixe pas le nombre de fausses alertes : la V1 affichait déjà un FPR de 41,14 % sur son test commun. Son écart validation/calibration est un problème de distribution des scores, que le seul déplacement du seuil ne peut pas expliquer.

La V2 modifie simultanément le partitionnement, le padding et le développement URL externe. Les contrôles à taille et famille de modèle constantes sont donc indispensables ; ils sont diagnostiques et ne permettent pas d'attribuer tout changement au CNN. Le test historique est connu et reste un diagnostic. Les nouveaux tests externes, réservés au préalable, n'ont été ouverts qu'après gel des candidats et seuils. Ils sont désormais consommés : une prochaine correction exige un autre lot pour une confirmation indépendante.

### Données, identités et causes établies

Le cache de 67 501 scans admissibles est conservé sans changement de labels. Les cinq rôles séparent entraînement des encodeurs, entraînement de fusion, validation, calibration et test diagnostique. Les composantes regroupent sites, locataires, doublons contrôlés, collisions d'encodage et 1 653 paires proches vérifiées. La fermeture est monotone ; le vocabulaire HTML est réappris sur le train jusqu'à stabilisation. La première tentative V2, encore traversée par 376 paires, est conservée mais disqualifiée.

L'audit retrouve aussi 280 paires vérifiées traversant les rôles V1, dont 161 impliquent le test. Les chiffres V1 restent reproductibles mais cette indépendance imparfaite empêche de considérer leur comparaison avec V2 comme un essai causal à protocole identique. Les familles HTML candidates non vérifiées restent en revue humaine ; une page d'erreur ne suffit pas à changer l'étiquette de réputation d'une URL.

La confusion source/classe est confirmée, ainsi que des tailles de groupes très différentes entre validation et calibration. Elle rend impossible une séparation causale simple entre signal de classe et signal de collecte. Le classifieur adversarial groupé est instable ; il ne prouve pas une cause unique. Les masques et la qualité de capture apportent du signal diagnostique, sans établir quelle proportion exacte des performances vient des artefacts.

### Correction URL et sélection avant test

L'inspection du corpus UCI a révélé que ses bénins sont tous des racines HTTPS. Un développement limité à UCI ne vérifie donc pas les chemins légitimes profonds. Un échantillon PhreshPhish fournit des adresses profondes réelles : 25 281 URL ont été acquises et 16 164 restent après exclusions d'identités. Environ 90 % des bénins de son train sont profonds. Les trois premiers shards natifs de chaque split forment un échantillon de convenance, avec ses limites de représentativité.

Les candidats URL sont réentraînés sur 65 295 observations, avec pondération train-only des quatre strates label × racine/profondeur. Le contrôle négatif mélange uniquement les labels train et recalcule les poids avec ces labels mélangés. Le CNN conserve convolutions multi-échelles et pooling masqué ; la baseline caractères TF-IDF/logistique et le HGB lexical utilisent les mêmes partitions. La moyenne des trois AP de validation, puis leur minimum en départage, est le critère fixé avant test. La baseline sélectionnée pour une URL seule n'est pas renommée CNN : la fusion conserve son encodeur CNN URL distinct.

'''
    text+=f"Le candidat autonome retenu est `{name}`. Le seuil commun FPR05 est **{freeze['external_url_policies'][name]['thresholds']['fpr05']:.6f}**, maximum des seuils FPR≤5 % des deux calibrations. Ce choix privilégie les fausses alertes ; son objectif conjoint rappel≥90 % / FPR≤5 % est **{freeze['external_url_policies'][name]['joint_target_status']}**. Le test ne change ni ce seuil ni le candidat.\n\n"
    text+=table(selected,['dataset','n','AP','precision','recall','FPR','FNR','FP','FN'])
    text+='\n![Courbes PR et ROC externes, checkpoints gelés](v2/figures/v2_external_pr_roc.png)\n\n![Scores externes et seuil commun figé](v2/figures/v2_external_scores.png)\n'
    text+='\n### Cas de débogage connus, après gel\n\n'+table(pd.read_csv(PUB/'known_debug_cases.csv'),['url','score','threshold','predicted_class'])
    text+='\nFacebook et Google restent des faux positifs. Wikipedia et GitHub sont prédits bénins. Aucun de ces cas connus ne constitue un nouveau test vierge ; aucune liste blanche ni révision opportuniste du seuil n’est ajoutée. L’amélioration agrégée des lots externes ne résout donc pas toute la généralisation aux adresses courantes.\n'
    text+='\n### Architecture multimodale et coût\n\nLes quatre encodeurs V2 sont neufs. URL et HTML produisent chacun 32 valeurs par convolutions 1D masquées ; le screenshot RGB 96×96 passe dans un CNN compact ; les 21 mesures techniques et leurs 21 masques passent dans un MLP. Les prétraitements ne voient que leur train autorisé. M1 moyenne les scores disponibles. M2 apprend sur 128 valeurs et quatre masques, après standardisation ajustée sur train_fusion. Les 11 sous-ensembles (six paires, quatre triplets, un quadruplet) sont évalués par moyenne et tête logistique : quatre unimodaux + deux fusions centrales + 22 variantes = 28 configurations principales. La moyenne pondérée est une expérience supplémentaire.\n\n'
    text+=table(hist.reset_index(),['model','n','AP','recall','precision','FPR','FP','FN'])
    text+=f"\nLes {cohort['v2_common_n']} observations complètes communes V1/V2 diffèrent des {cohort['v1_common_n']} complètes V1 : la disponibilité HTML V2 exige l’état ok, alors que V1 accepte aussi truncated. Les états des observations de différence sont {cohort['removed_states']}. Toutes les lignes appariées emploient exactement les mêmes identifiants. Le tableau available_historical_metrics.csv publie aussi la couverture sur tout l’ancien test et les abstentions par classe ; les observations incomplètes ne disparaissent pas du dénominateur global de phishing détectés.\n\n"
    text+='![Matrices historiques V2 au seuil max-F1 de calibration](v2/figures/v2_historical_confusion.png)\n\n![Courbes de validation des entraînements V2](v2/figures/v2_learning_curves.png)\n'
    text+='\n### Compromis opérationnel et incertitude\n\nLes politiques max-F1, coût égal, FPR05 et rappel90 sont calculées hors test. La calibration probabiliste Platt reste distincte : ajustement et mesure sur deux moitiés groupées de calibration, sans déploiement comme risque certifié. Le bootstrap rééchantillonne 500 fois des groupes entiers. Ses intervalles sont conditionnels aux checkpoints ; une seule graine profonde ne mesure pas la variabilité des entraînements. Les seuils ne garantissent pas leur contrainte sur une autre population. Une zone de rejet optimisée n’a pas été validée.\n\n'
    text+='![Compromis de quatre politiques gelées sur les tests externes](v2/figures/v2_threshold_tradeoff.png)\n'
    if (PUB/'external_group_bootstrap.csv').exists():
        intervals=pd.read_csv(PUB/'external_group_bootstrap.csv');intervals=intervals.loc[intervals.model.eq(name)]
        text+='\nIntervalles percentile à 95 %, bootstrap de domaines (500 réplications), pour le candidat URL sélectionné :\n\n'+table(intervals,['dataset','metric','low','high'])
    from v2_metrics import metrics as calculate
    strata=[]
    for dataset,d in external_frames:
        manifest=pd.read_parquet(OUT/('external_manifest.parquet' if dataset=='UCI967' else 'phresh_manifest.parquet'))
        joined=d.merge(manifest[['scan_id','target_url']],on='scan_id',validate='one_to_one')
        joined['root_url']=joined.target_url.map(lambda u:urlsplit(u).path in ('','/') and not urlsplit(u).query)
        joined['scheme']=joined.target_url.map(lambda u:urlsplit(u).scheme.lower())
        for field in ['root_url','scheme']:
            for value,g in joined.groupby(field):
                strata.append(dict(dataset=dataset,stratum=field,value=str(value),**calculate(g.label_id,g[name],freeze['external_url_policies'][name]['thresholds']['fpr05'])))
    pd.DataFrame(strata).to_csv(PUB/'external_url_structure_strata.csv',index=False)
    text+='\nLes strates externes racine/profondeur et protocole sont publiées séparément dans external_url_structure_strata.csv. Une strate sans les deux classes a AP/ROC-AUC non définies ; elle n’est pas supprimée pour embellir le bilan.\n'
    if (PUB/'controlled_url_diagnostic_metrics.csv').exists():
        text+='\n### Comparaison contrôlée URL\n\nMême famille TF-IDF/logistique et seuil commun 0,5 ; tailles et origines sont explicites. Le test historique est utilisé seulement après gel pour décrire ces écarts. Ces bras n’incluent pas la nouvelle pondération Phresh ; ils isolent certaines modifications, pas la totalité de la correction enrichie.\n\n'+table(pd.read_csv(PUB/'controlled_url_diagnostic_metrics.csv'),['model','training_n','historical_training_n','external_training_n','AP','recall','FPR'])
    text+='\n### RQ1, RQ2 et RQ3\n\nRQ1 : la fusion est évaluée sur une cohorte interne appariée, avec classement, erreurs et coût ; aucune supériorité externe multimodale n’est établie. RQ2 : deux calendriers historiques prédéfinis, purgés par groupes, et deux graines comparent URL, HTML, TECH et leur moyenne. Ils ne valident pas les quatre encodeurs neuronaux dans le futur. Les fenêtres se chevauchent ; les dates natives demandent encore clarification. RQ3 : 48 mesures Linux pandas/Spark local réellement exécutées sont conservées, JVM séparée ; elles ne démontrent pas un cluster distribué.\n\n'
    text+='### Limites et collecte suivante\n\nLe transfert image et le cache 128px dépassent le budget mesuré ; le CNN compact faible reste publié. La revue humaine des captures et labels, l’exhaustivité des quasi-doublons, les répétitions profondes et une collecte externe à quatre modalités restent ouvertes. Les annotations publiques sont héritées, sans revérification en ligne. Aucun site suspect n’est visité. Les tests externes URL ne valident pas les fusions.\n\nLa prochaine collecte doit croiser classes, périodes, sources, plateformes, racines et chemins, conditions HTTP et disponibilité des captures. Enregistrer provenance et heure de la réputation séparément du contenu capturé, conserver les échecs, contrôler les familles avant affectation et faire arbitrer les contradictions. Un nouveau lot scellé par sites et campagnes devra être annoté indépendamment puis ouvert une seule fois après préenregistrement des modèles, coûts FP/FN, calibration et seuils. Tout retour des résultats au développement consomme ce lot comme test final.\n'
    (PUB/'SCIENTIFIC_V2_SUPPLEMENT.md').write_text(text,encoding='utf8',newline='\n')
    save(PUB/'scientific_figures_manifest.json',dict(experiment=ACTIVE['experiment_id'],files=files,metrics_modified=False))
    catalog=PUB/'EXTERNAL_SOURCE_CATALOG.md'
    source=catalog.read_text(encoding='utf8')
    source=source.replace('Source crédible pour une étude URL/HTML ultérieure, pas une validation des quatre modalités. Aucun résultat de modèle n’est attribué à ce corpus dans V2.','Échantillon URL acquis par plages Parquet : 25 281 lignes brutes, 16 164 admissibles après exclusion des recouvrements ; train, validation, calibration et test natif séparés. Le test URL est ouvert après gel commun avec UCI. Aucun résultat HTML ou screenshot externe n’est revendiqué.')
    catalog.write_text(source,encoding='utf8',newline='\n')
    from v2_refresh_reports import main as refresh
    refresh();save(OUT/'scientific_outputs.json',dict(status='PASS_EXECUTION',figures=len(files)))
    print('V2_SCIENTIFIC_OUTPUTS_READY',len(files))


if __name__=='__main__':main()

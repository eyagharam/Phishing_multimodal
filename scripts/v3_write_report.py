"""Create the final scientific supplement from real V2/V3 evidence."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import precision_recall_curve,roc_curve
from v2_refresh_reports import table
OUT=ROOT/'artifacts/v3/url_correction';PUB=ROOT/'reports/v3'

def main():
    frozen=json.loads((OUT/'frozen.json').read_text(encoding='utf8'));evaluation=json.loads((OUT/'evaluation.json').read_text())
    selected=frozen['selected'];metrics=pd.read_csv(PUB/'new_test_metrics.csv')
    main=metrics.loc[(metrics.model.eq(selected)&metrics.policy.eq('fpr05'))|metrics.model.eq('URL_V2_REFERENCE')]
    probes=pd.read_csv(PUB/'known_debug_cases.csv');ci=json.loads((PUB/'paired_difference.json').read_text())['AP_selected_minus_v2_CI95']
    figures=PUB/'figures';figures.mkdir(exist_ok=True)
    d=pd.read_parquet(OUT/'new_test_predictions.parquet');fig,axes=plt.subplots(1,2,figsize=(10,4))
    for model,label,colour in [(selected,'URL V3 sélectionnée','#149a91'),('URL_V2_REFERENCE','URL V2 gelée','#10243c')]:
        precision,recall,_=precision_recall_curve(d.label_id,d[model]);fpr,tpr,_=roc_curve(d.label_id,d[model])
        axes[0].plot(recall,precision,label=label,color=colour);axes[1].plot(fpr,tpr,label=label,color=colour)
    axes[0].axhline(d.label_id.mean(),ls=':',color='gray');axes[0].set(xlabel='Rappel',ylabel='Précision',title='Nouveau lot réservé · PR')
    axes[1].set(xlabel='FPR',ylabel='TPR',title='Nouveau lot réservé · ROC')
    for ax in axes:ax.legend(fontsize=8);ax.set_xlim(0,1);ax.set_ylim(0,1)
    fig.tight_layout();fig.savefig(figures/'v3_new_test_curves.png',dpi=160);plt.close(fig)
    text='''# Correction complémentaire URL et livrable de soutenance

## Ce qui a été réalisé après la V2

Les poids V1 et V2 sont conservés. La nouvelle étude V3 traite la branche URL autonome ; elle ne rebaptise pas les quatre encodeurs et les fusions V2. Six pipelines légers sont réellement entraînés : n-grammes caractères globaux ou sans préfixe www, avec fréquence naturelle ou équilibre des classes, puis deux représentations hôte/chemin/mesures lexicales. Aucune whitelist n’est ajoutée et aucun label historique n’est modifié.

La décomposition du modèle V2 reconstruit exactement son logit : intercept plus somme des contributions TF-IDF pondérées. Les fragments fac, face ou ceboo ont une contribution positive pour Facebook. Cela établit une dépendance aux motifs lexicaux du modèle, pas la dangerosité du site ni une cause unique des biais. La représentation globale partage les n-grammes entre hôte et chemin. Les variantes séparant ces composants sont donc une expérience motivée, même si leur résultat peut être inférieur.

## Nouveau protocole fixé avant scores

Les shards natifs PhreshPhish 0003, 0004 et 0005 de chaque split ont été réservés avant le fitting. Seules les colonnes URL, label, date et identifiant sont acquises par plages Parquet. Aucun site n’est visité. Les identités de tout PhiShark, de tout UCI et des anciens shards Phresh sont exclues, ainsi que les domaines de débogage connus. Les composantes unissent domaines enregistrés avec suffixes privés, préfixes encodés et identifiants natifs ; les recouvrements du test natif avec le développement sont purgés. L’indépendance est contrôlée pour ces identités URL ; les contenus externes ne sont pas disponibles pour une fermeture exhaustive de leurs familles.

Il s’agit de nouveaux domaines dans le même corpus PhreshPhish, pas d’une nouvelle source de collecte ni d’un test prospectif. Les labels publics sont hérités. Une annotation indépendante en ligne n’est pas prétendue.

'''
    text+=table(pd.read_csv(PUB/'new_partition_counts.csv'))
    text+=f"\nL’apprentissage utilise {frozen['train_n']} URL autorisées. La sélection sur quatre validations retient `{selected}`, avec moyenne AP {frozen['candidate_scores'][selected]['mean_AP']:.6f}. Le seuil commun FPR05 est le maximum des seuils calculés sur les trois calibrations externes. Le gel précède le marqueur d’ouverture du nouveau test. Aucune nouvelle sélection ne suit ses résultats.\n\n"
    text+='### Validation des candidats\n\n'+table(pd.read_csv(PUB/'candidate_validation.csv'),['model','population','n','AP'])
    text+='\nDeux variantes structurées atteignent la limite de 300 itérations du solveur. Elles ne sont pas sélectionnées ; leurs scores restent des diagnostics d’optimisation incomplète. Le candidat retenu converge en six itérations. Un temps écoulé de fitting anormalement long est enregistré pour whole_natural ; la suspension ou charge de la machine n’est pas contrôlée. Ce temps mural ne permet pas d’affirmer un coût CPU de trois heures. Les mesures de coûts V2 restent séparées.\n'
    text+='\n## Résultat du nouveau test, sans réajustement\n\n'+table(main,['model','n','AP','precision','recall','FPR','FNR','FP','FN'])
    text+=f"\nL’intervalle bootstrap groupé à 95 % de la différence AP V3 moins V2 est [{ci[0]:.6f} ; {ci[1]:.6f}] sur 500 rééchantillonnages de composantes. Il est négatif : cette expérience ne démontre pas une amélioration du classement. Elle réduit les faux positifs au prix de davantage de phishing manqués. Il ne faut donc pas présenter la nouvelle version comme une correction universelle. Le choix du candidat reste celui fixé sur validation ; le test ne sert pas à désigner un autre gagnant. L’objectif conjoint FPR≤5 % et rappel≥90 % est **{frozen['policies'][selected]['joint_target_status']}**.\n\n"
    text+='![Courbes sur les nouveaux domaines réservés, modèles et seuils gelés](v3/figures/v3_new_test_curves.png)\n'
    text+='\n### Cas connus et revue humaine\n\n'+table(probes,['url','score','threshold','predicted_class'])
    text+='\nGoogle est prédit bénin par le candidat V3, mais Facebook reste un faux positif. Ces sondes connues ne sont ni une preuve indépendante ni une base d’ajustement opportuniste. La file privée de revue des erreurs comporte '+str(evaluation['review_rows'])+' observations, avec statut unreviewed, proposition de label vide et champ de preuve indépendante. Aucun label n’est corrigé automatiquement. Les 4 712 candidats HTML historiques restent distincts de cette file et ne sont pas tous des erreurs de labels.\n\n'
    text+='Les analyses racine/profondeur sont publiées séparément. La classe annotée peut décrire la réputation d’une URL alors que la capture montre une page expirée ou 404. Il faut conserver ces deux informations, examiner la date et les redirections et faire arbitrer les contradictions. Le score brut reste non certifié comme probabilité de risque.\n'
    text+='\n## Contributions et réponses au sujet\n\n'
    text+='Le projet fournit un pipeline CRISP-DM traçable, quatre encodeurs neufs V2, M1 et M2, les 22 ablations supplémentaires, les politiques de décision gelées, les diagnostics de fuite et biais, une interface hors ligne et une comparaison pandas/Spark local mesurée. Les résultats défavorables sont conservés.\n\n'
    text+='RQ1 : M1 et M2 sont comparées aux quatre unimodaux sur les mêmes 13 208 scans complets V2, avec AP respectives de 0,953295 et 0,964884. Les gains sont internes et diagnostiques ; ils ne prouvent pas une robustesse externe multimodale. Les anciens 13 212 scans V1 diffèrent de quatre HTML tronqués, et la comparaison appariée V1/V2 emploie les mêmes 13 208 identifiants.\n\n'
    text+='RQ2 : deux calendriers et deux graines comparent trois modalités classiques et leur moyenne sur des observations futures communes, avec groupes purgés. Les fenêtres se chevauchent, les dates doivent être clarifiées et les quatre réseaux temporels ne sont pas validés. Une expérience URL seule n’est pas substituée à la fusion.\n\n'
    text+='RQ3 : 48 mesures locales Linux comparent pandas/PyArrow et Spark local sur quatre volumes et deux scénarios, avec relecture exacte et démarrage JVM séparé. Le volume tabulaire maximal est 67 501 lignes ; il ne représente pas le coût de capture des archives brutes. Aucun cluster distribué n’a été testé.\n'
    text+='\n## Limites indispensables et collecte suivante\n\n'
    text+='La confusion source/classe historique reste majeure. L’AP élevée de validation ne suffit pas à prouver la généralisation : l’indépendance des groupes, les familles de contenus, la composition et la disponibilité des captures changent la difficulté. La part causale précise des artefacts n’est pas identifiée. Les représentations d’image restent faibles ; aucun transfert préentraîné complet n’est revendiqué. La variance des entraînements profonds sur plusieurs graines est ouverte. Les sources externes disponibles ici ne livrent pas les quatre modalités compatibles ; la validation quadrimodale externe est BLOCKED_DATA. Les tests logiciels et la parité d’inférence ne lèvent pas ces limites scientifiques.\n\n'
    text+='La prochaine collecte doit croiser classes, périodes, sources, plateformes et conditions HTTP/capture. Enregistrer séparément URL originale, redirections, label de réputation, source et date du label, heure UTC et contenu capturé, qualité HTML/image, disponibilité technique et empreintes. Prévoir deux annotateurs et arbitrage pour les contradictions. Définir les familles avant affectation des rôles ; garder les échecs et pages difficiles. Aucun changement de modèle, feature, calibration ou seuil après ouverture du prochain lot scellé. Une modification ultérieure nécessite un autre lot.\n\n'
    text+='## Restitution de soutenance\n\nLe mémoire LaTeX conserve étude de l’existant, méthodologie, choix techniques, expériences, analyse critique, limites et perspectives. La présentation principale comporte 12 diapositives, un budget de 12 minutes de parole, 2 minutes de démonstration locale et 1 minute de marge. Le script et les notes donnent les sources et les transitions. Cette durée est planifiée ; les auteurs doivent encore répéter oralement avec leur propre débit. Aucun entraînement ni accès à un site suspect n’est nécessaire pendant la démonstration.\n'
    (PUB/'SCIENTIFIC_SYNTHESIS.md').write_text(text,encoding='utf8',newline='\n')
    literature='''# Complément critique aligné sur les références du sujet

## Vulfin et al. (2026)

L’article éditeur décrit quatre branches spécialisées et un vote pondéré, avec attribution par SHAP, Grad-CAM ou attention. Il motive notre comparaison entre preuves indépendantes et fusion tardive. Son système lourd et son corpus diffèrent du nôtre : ses scores ne sont pas des résultats reproductibles de PhiShark. Nos contributions linéaires expliquent un logit local ; elles ne remplacent pas une explication visuelle ni une validation causale.

Source primaire : https://www.mdpi.com/2504-4990/8/1/11

## CrossPhire (Almakhamreh et Bozkir, 2026)

Le travail compare des fusions et évalue plusieurs jeux de données, avec un intérêt particulier pour le texte visible et la généralisation entre corpus. Il motive l’ablation et la séparation entre bon classement interne et robustesse externe. Nos encodeurs gelés et notre petit CNN image ne reproduisent pas son apprentissage conjoint ; ses résultats ne doivent pas être transférés à notre prototype.

Source primaire : https://www.mdpi.com/2076-3417/16/2/751

## PhishAgent (Cao et al., 2024)

Le résumé des auteurs présente un agent multimodal avec bases de connaissances et reconnaissance de marques. Il rappelle qu’un motif lexical de marque ne suffit pas à identifier l’intention d’une page. Notre interface hors ligne ne réimplémente ni agent, ni recherche en ligne, ni ces capacités de reconnaissance ; cette approche est une perspective distincte.

Source primaire : https://arxiv.org/abs/2408.10738

## Aljofey et al. (2022)

L’article associe URL, liens et texte HTML à un classifieur classique. Il justifie une baseline TF-IDF et des mesures par catégorie de features avant d’adopter un réseau plus complexe. Les auteurs soulignent des limites de langue et de contenu obscurci. Notre étude ajoute image, technique et contrôle des familles, avec un protocole et des données différents ; aucun classement direct de scores n’est valide.

Source primaire : https://www.nature.com/articles/s41598-022-10841-5

## FusionNet (Sun et al., 2023)

Référence tri-modale indiquée dans le sujet et retrouvée dans le sommaire officiel des actes HPCC/DSS/SmartCity/DependSys 2023. Le texte intégral n’a pas été audité ici : aucune architecture détaillée ou métrique nouvelle n’est inventée. L’intérêt pour le projet est la question d’une fusion URL/HTML/visuel, distincte d’un benchmark URL seul.

Catalogue primaire des actes : https://www.proceedings.com/content/073/073917webtoc.pdf

## Dritsas et Trigka (2025)

Référence Big Data fournie dans le sujet, DOI 10.1109/ACCESS.2025.3552042. Le texte éditeur n’est pas accessible dans cette session ; aucune performance de cet article n’est reprise comme preuve locale. Notre conclusion repose sur les 48 mesures exécutées, et non sur une promesse générale de passage à l’échelle de Spark.
'''
    (PUB/'LITERATURE_SUBJECT_ALIGNMENT.md').write_text(literature,encoding='utf8')
    print('V3_SCIENTIFIC_REPORT_READY')

if __name__=='__main__':main()

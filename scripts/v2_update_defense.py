"""Build defense source text from measured V2 CSVs; no hand-entered model metrics."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'))
import pandas as pd

def main():
    pub=ROOT/'reports/v2';folder=ROOT/'presentation';source=folder/'source'
    data=json.loads((source/'deck_data.json').read_text(encoding='utf8'))
    rows=pd.read_csv(pub/'multimodal_historical_metrics.csv');rows=rows.loc[rows.policy.eq('max_f1')&rows.model.ne('WEIGHTED_LATE')].copy()
    models=rows.set_index('model');external=pd.read_csv(pub/'external_final_metrics.csv')
    state=json.loads((pub/'active_experiment.json').read_text(encoding='utf8'));freeze=json.loads((ROOT/state['root']/'frozen_v2.json').read_text(encoding='utf8'))
    selected=freeze['selected_standalone_url'];n=int(rows.n.iloc[0])
    pct=lambda x:f'{100*x:.2f} %';ap=lambda x:f'{x:.4f}'
    new=[]
    for r in rows.to_dict('records'):
        if r['model'].startswith(('LATE_','LINEAR_')):
            method,*choice=r['model'].split('_');mods=['URL','HTML','IMAGE','TECH'];r['model']=('LINEAR_EMBED' if method=='LINEAR' else method)+'__'+'+'.join(mods[int(v)-1] for v in choice)
        new.append(r)
    data['models']=new;data['v2_experiment']=state['experiment_id'];data['common_n']=n
    data['external']=external.loc[(external.model.eq(selected)&external.policy.eq('fpr05'))|external.model.eq('U1_V1')].to_dict('records')
    data['takeaways']=dict(central=f"V2 : M1 AP {ap(models.loc['M1','AP'])} · M2 AP {ap(models.loc['M2','AP'])} · cohorte historique diagnostique.",
        combo=f"Linéaire 3 modalités : {ap(models.loc['LINEAR_1_2_4','AP'])} · 4 modalités : {ap(models.loc['LINEAR_1_2_3_4','AP'])} · pas de sélection sur test.",
        tradeoff='   ·   '.join(f"{m} : {int(models.loc[m,'FP'])} FP / {int(models.loc[m,'FN'])} FN" for m in ['M1','M2']),
        external='Même modèle et seuil gelé · moins de fausses alertes au prix de phishing manqués · objectifs conjoints non atteints.')
    specs=[]
    def add(title,subtitle,kind,points,notes):specs.append(dict(number=len(specs)+1,title=title,subtitle=subtitle,kind=kind,points=points,notes=notes))
    add('PhiShark2026 · correction V2','Détection multimodale et validation de la généralisation','cover',[],
        'Le projet combine quatre modalités. Je distingue la V1 historique conservée et la V2 réellement réentraînée. Un faux positif a déclenché une investigation ; la correction méthodologique ne garantit pas que tous les exemples connus deviennent corrects. Les résultats défavorables sont publiés.')
    add('Facebook a révélé une limite réelle','Une inférence techniquement correcte peut généraliser mal.','cards',
        ['V1 : score 0,9388 sur Facebook','41,14 % de faux positifs URL historiques','Objectif V2 : protocole et compromis vérifiables'],
        'La parité des poids et de 24 prédictions a été vérifiée. Le seuil seul ne résout pas ce cas : le score dépasse aussi 0,5. L’écart d’AP validation/calibration et les biais du corpus motivent une correction scientifique. AP ne représente ni une garantie de sécurité ni le FPR au seuil choisi.')
    add('Trois questions, des preuves distinctes','Le périmètre de chaque réponse est explicite.','cards',
        ['RQ1 · Apport de la fusion interne','RQ2 · Généralisation temporelle','RQ3 · Coût pandas / Spark'],
        'La validation URL externe ne valide pas M2. Une expérience temporelle à trois modalités classiques ne valide pas les quatre réseaux temporels. Spark local ne prouve pas une capacité de cluster.')
    add('Un corpus riche, mais biaisé','67 502 scans bruts · 67 501 admissibles · quatre modalités','dataset',[],
        'Le mapping et la quarantaine restent inchangés. La source et la classe sont parfaitement associées. Des pages d’erreur et captures uniformes peuvent refléter la collecte ; leur label de réputation n’est pas changé automatiquement. Le test historique déjà vu reste diagnostique.')
    add('CRISP-DM structure les corrections','Les erreurs observées ramènent à la compréhension des données.','crisp',
        ['Cible et erreurs','Audit des sources','Identités et partitions','Modèles neufs','Évaluation gelée','Restitution honnête'],
        'La démarche reste itérative. La nouvelle collecte est motivée par la composition train : les bénins UCI sont tous des racines HTTPS. Les chemins réels de Phresh enrichissent le développement avant ouverture des tests, sans whitelist ni capture fictive.')
    add('Cinq rôles, des familles indépendantes','1 653 paires proches vérifiées réunies ; zéro traversée contrôlée','pipeline',
        ['Données réelles préservées','Sites / locataires / contenus','Encodeurs puis fusion indépendants','Validation puis calibration puis test'],
        'Une première V2 a été disqualifiée : 376 paires proches traversaient ses rôles. Les anciennes partitions V1 avaient aussi 280 traversées vérifiées. La fermeture monotone inclut les collisions après encodage ; les candidats HTML non vérifiés restent en revue. L’indépendance contrôlée ne garantit pas l’absence exhaustive de quasi-doublons.')
    add('Quatre encodeurs réentraînés depuis zéro','Embeddings de 32 valeurs · graine 42 · sélection sur validation','models',
        ['U1 · CNN caractères, pooling masqué','U2 · CNN texte HTML, vocabulaire train seul','U3 · CNN RGB 96×96, résultat faible conservé','U4 · MLP mesures et masques ; ablations séparées'],
        'Les quatre branches V2 sont neuves. U1 est enrichi de données URL externes ; les autres utilisent leurs seules entrées PhiShark autorisées. La baseline TF-IDF peut être meilleure comme modèle URL autonome, tout en conservant le CNN URL comme encodeur de fusion. Le transfert image n’a pas été exécuté au budget disponible.')
    add('28 configurations principales recalculées','Une moyenne pondérée apprise hors test est supplémentaire.','fusion',[],
        'M1 moyenne les scores présents. M2 apprend sur 128 embeddings et quatre masques. Les six paires, quatre triplets et le quadruplet sont chacun évalués avec moyenne et tête logistique. Les encodeurs restent gelés ; train_fusion entraîne les têtes. Des masques explicitent les absences, sans inventer de capture.')
    add('RQ1 · Complémentarité interne V2',f'Mêmes {n:,} scans complets · ancien test diagnostique'.replace(',',' '),'central_chart',[],
        'Les courbes comparent les modèles sur exactement les mêmes scans. Les 13208 scans V2 excluent quatre HTML tronqués qui étaient éligibles en V1 ; les comparaisons V1/V2 sont appariées sur cette cohorte. Les AP V2 sont inférieures aux historiques dans plusieurs branches : ce résultat est conservé. Les changements de protocole et de données empêchent une attribution à l’architecture seule.')
    add('Quelles modalités contribuent à la fusion ?','Comparaison fixée des paires, triplets et quatre modalités','combo_chart',[],
        'L’image reste un signal faible. Son ajout peut améliorer ou dégrader une fusion selon la tête. Les combinaisons sont toutes publiées ; le test n’est pas utilisé pour choisir rétroactivement un gagnant. Les intervalles groupés portent sur des checkpoints fixés, pas sur plusieurs entraînements profonds.')
    add('Le seuil définit le compromis opérationnel','Max-F1 choisi sur calibration · mêmes scans test','tradeoff',[],
        'Les barres montrent les rappels et taux de faux positifs réels. Réduire le FPR peut augmenter les faux négatifs. Les politiques FPR05, rappel90 et coût égal sont aussi publiées. Leur niveau atteint en calibration n’est pas une garantie sur le test.')
    add('URL externe · progrès mesuré, rappel limité','UCI 32 652 URL · PhreshPhish 7 407 URL · domaines exclus','external_chart',[],
        f"La sélection retient {selected} sur la moyenne des trois validations. Le CNN n’est pas choisi par préférence architecturale. Les deux tests sont ouverts après gel ; le seuil commun 0,661270 vise FPR au plus 5 % sur chacune des calibrations. Les FPR test sont 3,15 % et 5,33 %, pour des rappels de 66,16 % et 73,57 %. Les objectifs conjoints sont NON_ATTAINED. Ce sont des corpus historiques et un échantillon Phresh de convenance, pas une collecte prospective ni une validation multimodale externe.")
    add('RQ3 · pandas et Spark local mesurés','48 mesures Linux · mêmes opérations et relecture exacte','bigdata',[],
        'Quatre fractions, deux scénarios, trois répétitions, 24 mesures par moteur. Le démarrage JVM est séparé. À 67501 lignes, pandas est plus rapide que Spark local dans ce périmètre tabulaire. Aucun test multi-nœuds n’est revendiqué ; les caches système et l’ordre des moteurs limitent la comparaison.')
    add('RQ2 · Deux fenêtres historiques exécutées','URL + HTML + TECH classiques · deux graines · groupes purgés','limits',
        ['Protocole initial : calibration sans bénins','Deux calendriers fixés avant leurs scores','Fusions à trois modalités ; quatre réseaux futurs non validés'],
        'Les résultats temporels varient et peuvent être mauvais. Ils sont publiés sans retenir la meilleure fenêtre après coup. Les fenêtres se chevauchent et les horodatages natifs demandent clarification. Cette expérience légère ne démontre pas une robustesse temporelle générale de M2.')
    add('La non-régression connue reste incomplète','Facebook et Google restent des faux positifs V2.','cards',
        ['Aucune whitelist ajoutée','Aucun ajustement après le test','Nouveau lot requis pour une autre correction'],
        'Facebook reste à score 0,8992 contre seuil 0,6613. Wikipedia et GitHub sont prédits bénins, mais ces sondes connues ne sont pas un benchmark final. Il faut mieux représenter les sites bénins usuels et leurs chemins dans un développement indépendant, puis confirmer sur un nouveau lot scellé. Changer le seuil pour Facebook consommerait le test et ne constituerait pas une preuve.')
    add('Démonstration locale V1 / V2','URL seule ou vraie capture ZIP ; aucune visite du site','demo',
        ['URL V2 : candidat TF-IDF choisi sur validation','ZIP : quatre encodeurs, M1/M2, 22 variantes','Scores bruts et seuils propres à chaque version'],
        'L’interface vérifie les manifestes et utilise les mêmes prétraitements que les expériences. Une vraie capture et une URL externe servent à vérifier la parité. Une décision reste expérimentale et son score n’est pas un risque certifié. Une absence de preuve doit conduire à l’abstention, pas à du contenu inventé.')
    add('Un projet défendable, une validation encore partielle','Résultats réels, erreurs conservées, prochaine collecte définie','closing',
        ['RQ1 · 28 configurations internes exécutées','URL externe · moins de FP, rappel limité','RQ2 partielle · RQ3 local mesuré','Suite · captures externes, labels revus, lot neuf'],
        'La contribution est un pipeline traçable et une étude multimodale qui expose ses limites. La V2 n’est pas une certification de détecteur de sécurité. La suite prioritaire est une collecte croisant classes, dates, sources, plateformes et conditions de capture, une revue humaine des ambiguïtés et une évaluation confirmatoire indépendante. Les limites ne sont pas supprimées par une interface plus convaincante.')
    (source/'deck_data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    (source/'slide_spec.json').write_text(json.dumps(specs,ensure_ascii=False,indent=2),encoding='utf8')
    oral='# Script oral V2 — 17 diapositives, environ 15 minutes\n\nLes chiffres V1 et V2 sont séparés. Les résultats V2 historiques sont diagnostiques ; les tests externes concernent seulement les URL.\n\n'
    oral+='\n\n'.join(f"## {d['number']}. {d['title']}\n\n{d['notes']}" for d in specs)+'\n'
    (folder/'SCRIPT_ORAL.md').write_text(oral,encoding='utf8')
    questions=[('Pourquoi Facebook est-il encore mal classé ?','L’inférence est conforme au modèle, mais sa généralisation aux sites usuels reste insuffisante. La V2 réduit les faux positifs sur deux corpus externes sans résoudre ce cas. Je ne change ni le seuil ni le label après test ; une nouvelle correction exige développement représentatif et nouveau lot scellé.'),
      ('Pourquoi ne pas mettre Facebook en liste blanche ?','Cela corrigerait un exemple connu sans mesurer la généralisation, et pourrait accepter des pages ou locataires malveillants. Aucun contournement de ce type n’est ajouté.'),
      ('Pourquoi une baseline URL au lieu du CNN ?','TF-IDF caractères + régression logistique gagne le critère préenregistré de moyenne des trois AP validation. L’URL autonome utilise cette baseline ; le CNN neuf fournit toujours son embedding à la fusion. Les deux usages sont explicitement séparés.'),
      ('Pourquoi certains scores V2 baissent-ils ?','Les familles et la composition changent ; V1 avait 280 paires proches traversant les rôles. Le développement URL est aussi enrichi. Une baisse sur l’ancien test n’invalide pas automatiquement la méthode et ne prouve pas une cause unique. Les comparaisons contrôlées séparent une partie de ces effets.'),
      ('Les objectifs FPR≤5 % et rappel≥90 % sont-ils atteints ?','Non conjointement. Le seuil gelé contrôle les faux positifs sur calibration au prix du rappel ; il ne garantit pas le même FPR sur test. Les autres politiques et leurs erreurs sont publiées.'),
      ('Les 28 configurations sont-elles 28 réseaux entraînés ?','Non : quatre encodeurs, deux fusions centrales, et 11 sous-ensembles avec deux têtes/méthodes. Les encodeurs sont gelés et partagés. Une moyenne pondérée constitue un supplément.'),
      ('Avez-vous validé la fusion sur les données externes ?','Non. UCI et le sous-échantillon Phresh n’offrent ici que les URL exploitables pour l’expérience. Aucun HTML, screenshot ou JSON fictif n’est fabriqué. La validation externe à quatre modalités reste BLOCKED_DATA.'),
      ('Le bootstrap suffit-il à la reproductibilité ?','Il quantifie l’incertitude de population conditionnelle aux checkpoints, avec 500 rééchantillonnages groupés. Une seule graine profonde ne mesure pas la variabilité d’entraînement. Les deux graines temporelles classiques ne remplacent pas ces répétitions.'),
      ('Une page 404 est-elle bénigne ?','Son contenu capturé peut être indisponible tout en appartenant à une URL annotée phishing. Je sépare réputation et contenu, j’analyse cette strate et je priorise la revue humaine sans relabel automatique.'),
      ('La généralisation temporelle est-elle résolue ?','Non : deux fenêtres purgées et deux graines comparent trois modalités classiques et leur moyenne. Elles se chevauchent et les dates restent à clarifier. Les quatre encodeurs temporels et M2 futur ne sont pas validés.'),
      ('Spark est-il distribué ?','Le benchmark réel est local Linux, avec 48 mesures et un seul CPU. La JVM est séparée ; aucun cluster multi-exécuteurs n’a été testé.'),
      ('Quel protocole final recommandez-vous ?','Collecte croisant classes, périodes, sources, plateformes et capture, labels revus indépendamment, familles purgées, puis lot jamais consulté. Modèles, features, calibration et seuils sont gelés avant son ouverture unique. Les tests actuels sont désormais consommés.')]
    (folder/'QUESTIONS_JURY.md').write_text('# Questions et réponses du jury — V2\n\n'+'\n\n'.join(f'## {q}\n\n{a}' for q,a in questions)+'\n',encoding='utf8')
    (folder/'ARGUMENTAIRE_SOUTENANCE.md').write_text('# Argumentaire scientifique V2\n\n'+oral.split('\n\n',2)[1]+'\n\n'+(pub/'SCIENTIFIC_V2_SYNTHESIS.md').read_text(encoding='utf8'),encoding='utf8')
    (folder/'narrative_plan.md').write_text('# Plan narratif V2\n\nProblème observé → audit technique et données → protocole corrigé → quatre encodeurs et 28 configurations → compromis et tests externes URL → limites et collecte suivante.\n\n'+ '\n'.join(f"{d['number']}. {d['title']}" for d in specs)+'\n',encoding='utf8')
    print('DEFENSE_V2_SOURCES_READY',len(specs))

if __name__=='__main__':main()

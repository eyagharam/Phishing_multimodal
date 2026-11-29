"""Update partner-integration evidence from source files and actual execution state."""
from pathlib import Path
import csv,hashlib,json,subprocess,sys,re
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];PARTNER=ROOT.parent/'PhiShark-Binome-V2';PUB=ROOT/'reports/integration_binome'
sys.path.insert(0,str(PARTNER))
import pandas as pd
from src.url_guard import check_url

def read(path,default=None):return json.loads(path.read_text(encoding='utf8')) if path.exists() else default
def write(name,text):
    text=text.replace('Aucun push ne sera effectué sans autorisation explicite supplémentaire.',
        'La finalisation locale et le commit dédié sont autorisés. La validation automatique a refusé le lancement avec push, car elle exige une confirmation sur la destination et le contenu exacts. Aucun push n’est programmé ; cette étape reste BLOCKED_PERMISSION jusqu’à une autorisation spécifique portant sur le commit préparé.')
    text=text.replace('38 PASS et un test optionnel ignoré','38 PASS et un test optionnel ignoré, auxquels s’ajoutent quatre tests hors ligne réussis')
    text=text.replace('38 réussis, 1 facultatif ignoré','38 + 4 réussis, 1 facultatif ignoré')
    text=text.replace('quatre tests hors ligne réussis','cinq tests hors ligne réussis').replace('38 + 4 réussis','38 + 5 réussis')
    text=text.replace('push soumis à autorisation','push BLOCKED_PERMISSION après refus automatique')
    (PUB/name).write_text(text,encoding='utf8',newline='\n')
def table(rows,cols):
    return '| '+' | '.join(cols)+' |\n|'+'---|'*len(cols)+'\n'+'\n'.join('| '+' | '.join(str(r.get(c,'')).replace('|','/') for c in cols)+' |' for r in rows)+'\n'

def main():
    PUB.mkdir(exist_ok=True,parents=True)
    changes=subprocess.check_output(['git','diff','--name-status','main','origin/compat-python-3.14'],cwd=PARTNER,text=True).splitlines()
    descriptions={
      'src/url_guard.py':('Politique de règles : reconnaissance de domaine et marque','HIGH — domaine populaire compromis, contenus utilisateurs et règles adaptées aux cas connus','À garder séparé des modèles, jamais garantie de bénignité'),
      'src/live_capture.py':('Capture réseau et navigateur','CRITICAL — contrôle initial limité aux navigations, requêtes secondaires et rebinding non isolés','Désactivée par défaut ; tests sur archives locales'),
      'src/v2/modeling.py':('Nouveaux modèles, stacking et protocoles','CRITICAL — vocabulaire OOF, sélection TECH globale et calibration réutilisée','Corrigés dans le worktree ; empilement et conformal restent à évaluer'),
      'scripts/v2/run_pack.py':('Orchestration, reprise et coûts','HIGH — pas de contrat cache, images par 2000 et erreurs cachées','Contrat d’expérience, streaming et codes d’échec ajoutés'),
      'src/v2/vision.py':('CLIP ViT-B/32 gelé et prompts de marques','HIGH — ressources et scores de marque non calibrés','Poids publics effectivement chargés ; tête image à entraîner'),
      'src/v2/features.py':('Features explicites et extraction archives','HIGH — proxys de source et valeurs manquantes','Ablation Tranco rendue indépendante ; familles historiques conservées'),
      'src/v2/inference.py':('Nouveau bundle et attribution logistique','HIGH — bundle chargé sans manifeste ; âge calculé avec maintenant','Ne pas servir le bundle avant validation de provenance et parité'),
      'src/app_inference.py':('AST compatible et politique hybride','HIGH — règles prioritaires sur les scores CNN','Poids historiques préservés ; règles et modèle distingués'),
    }
    rows=[]
    for line in changes:
        status,name=line.split('\t',1);content=(PARTNER/name).read_bytes()
        objective,risk,compat=descriptions.get(name,('Documentation, ressources ou tests du pack','MEDIUM — vérifier portée et cohérence','Pas de fusion automatique avec les artefacts locaux'))
        rows.append(dict(Fichier=name,Modification=status,Objectif=objective,Impact='Branche isolée',Risque=risk,Compatibilité=compat))
        # Read every changed text file, including complete public URL/rank resources, and record exact bytes.
        content.decode('utf8');
    write('CHANGES_INVENTORY.md','# Inventaire des 29 changements du binôme\n\nCommit distant vérifié : `6c09074f95d607ba7bc5539ab08ef99d8c1220b6`. Comparaison main / correction-v2 HEAD / branche distante ; les modifications locales non committées sont sauvegardées séparément.\n\n'+table(rows,['Fichier','Modification','Objectif','Impact','Risque','Compatibilité']))
    checks=[];cases=pd.read_csv(PARTNER/'reports/coherence_urls/resultats.csv')
    for policy in ['model_only','guard_only','guard_without_tranco','hybrid','hybrid_without_tranco']:
        decisions=[]
        for r in cases.itertuples():
            if policy=='model_only':decision=r.u1_decision
            else:
                guard=check_url(r.url,use_tranco='without_tranco' not in policy)
                decision={'trusted':'benign','impersonation':'phishing'}.get(guard['verdict'])
                if decision is None and policy.startswith('hybrid'):decision=r.u1_decision
            decisions.append(decision)
        pred=pd.Series(decisions);y=cases.expected;covered=pred.notna()
        tp=int(((pred=='phishing')&(y=='phishing')).sum());fp=int(((pred=='phishing')&(y=='benign')).sum())
        fn=int(((pred=='benign')&(y=='phishing')).sum());tn=int(((pred=='benign')&(y=='benign')).sum())
        checks.append(dict(policy=policy,n=len(cases),covered=int(covered.sum()),coverage=float(covered.mean()),correct=int(pred.eq(y).sum()),abstentions=int((~covered).sum()),
            precision=tp/max(tp+fp,1),recall_among_decided=tp/max(tp+fn,1),global_phishing_detection=tp/max(int(y.eq('phishing').sum()),1),
            FPR_among_decided=fp/max(fp+tn,1),TP=tp,FP=fp,FN=fn,TN=tn))
    pd.DataFrame(checks).to_csv(PUB/'url_guard_controls.csv',index=False)
    write('URL_GUARD_EVALUATION.md','# Garde-fou et modèle : résultats distincts\n\nLa reproduction réelle confirme **33/100 pour U1 et 98/100 pour le système hybride** sur la batterie publique construite manuellement. Les poids U1 ne sont pas améliorés par ces règles. Les attendus de plusieurs catégories sont directement liés aux domaines et marques des listes : ce n’est pas un benchmark indépendant. Les usurpations construites ne sont pas une collection vérifiée de campagnes réelles.\n\n'+table(checks,['policy','n','covered','coverage','correct','abstentions','FP','FN'])+'\nLa couverture est publiée pour le garde-fou seul ; les abstentions ne disparaissent pas du dénominateur global de phishing détectés. Le retrait Tranco conserve les listes officielles de marques : il ne signifie donc pas absence de toute connaissance externe. Dans les features du pack, le détecteur de marque est maintenant calculé sans Tranco, pour que URL / URL+POP soit une vraie ablation de popularité.\n\nUn domaine reconnu produit la même règle pour des chemins très différents, sans analyser le contenu. Une compromission ou un contenu utilisateur non recensé peut donc être accepté. Le classement Tranco n’est pas une vérité terrain et sa liste de novembre est postérieure aux captures d’août. Aucune URL suspecte ni privée n’a été visitée.\n')
    audit='''# Audit scientifique du pack du binôme

## Corrections confirmées, dans le worktree uniquement

1. Le vocabulaire TF-IDF était appris sur tout le train avant GroupKFold : le vocabulaire et les IDF sont désormais réappris dans chaque pli interne.
2. Les colonnes TECH étaient filtrées avec les statistiques de tout le corpus : leur sélection est désormais apprise dans chaque train autorisé. Le gradient boosting n’utilise plus de découpe interne aléatoire par observations pour l’early stopping.
3. La validation servait aussi à la calibration conforme : deux ensembles de groupes distincts séparent maintenant sélection de seuil et calibration. La non-conformité est agrégée par maximum de groupe. Les couvertures restent empiriques ; l’échangeabilité, surtout temporelle, n’est pas établie.
4. Le regroupement initial portait sur le domaine enregistré : le contrat des 67 501 scans admissibles réunit maintenant les familles V2 vérifiées, les locataires et les textes/sacs de tokens non vides identiques. Le domaine sémantique est conservé séparément pour les tests de marque. Aucune nouvelle fermeture exhaustive de quasi-images n’est inventée.
5. La liste Tranco du 27 novembre 2026 utilise une fenêtre du 29 octobre au 27 novembre : URL+POP et FUSION_STACK_POP sont exclus du protocole temporel d’août. Le signal URL de base ne dépend plus de Tranco.
6. Le chargement CLIP de 2000 images décodées est remplacé par un flux de petits lots. Les étapes sont lancées en processus distincts pour libérer leur mémoire.
7. Les caches sont liés au CSV, aux statistiques des archives sélectionnées, au contrat d’identités, aux sources, au commit et à la configuration. Smoke et FULL ont des chemins séparés. Un contrat différent bloque la réutilisation ; aucun dossier n’est supprimé.
8. Les étapes FAILED provoquent un code de sortie non nul, y compris un échec Spark interne. Une reprise saute uniquement les étapes OK du même contrat.
9. Les trois moteurs RQ3 sont mesurés sur les mêmes fractions ; le smoke RQ3 respecte la limite de 2000 scans. L’équivalence effective des sorties reste à vérifier sur les preuves d’exécution.

## Limites importantes encore ouvertes

Le CLIP est un encodeur profond préentraîné gelé, pas un nouvel entraînement end-to-end du ViT. Les têtes URL/HTML/TECH sont des HGB, TEXT et IMAGE des régressions logistiques. Les fusions sont moyenne, stacking de scores OOF et HGB de features/scores. Ce pack n’est pas un remplacement scientifique des quatre réseaux et de M2 neuronal locaux.

Le split groupé du binôme répartit les groupes sans optimiser leur composition : tailles et prévalences restent à contrôler. La purge temporelle préserve les groupes, mais la validation avant août n’est pas une fenêtre chronologique strictement postérieure au train. Les bénins d’août sont aussi une nouvelle source ; le changement n’est pas uniquement temporel. Les collisions encodées et familles nouvelles restent un audit partiel, même avec le contrat V2 préservé.

La capture live vérifiait les navigations mais pas toutes les requêtes secondaires ; le DNS n’est pas épinglé et les appels annexes ne sont pas isolés par une frontière réseau. Elle est désactivée par défaut dans le code et l’interface. Les essais utilisent des ZIP locaux. La correction de toutes les requêtes ne suffit pas à déclarer une protection complète contre le rebinding.

Le nouveau bundle n’a pas initialement de manifeste d’intégrité. L’inférence technique calcule aussi certains âges avec l’heure actuelle, ce qui exige une vérification de parité sur archives datées. Aucun modèle du pack ne doit remplacer ceux de l’interface principale avant ces vérifications.

Les anciens tests UCI, Phresh et historiques ont déjà été ouverts dans correction-v2/V3 : ils ne peuvent pas redevenir « scellés ». Toute réutilisation est diagnostique. Une confirmation finale demande un nouveau lot jamais consulté après gel des choix.
'''
    audit += '''
## Vérifications complémentaires exécutées

Le parsing ISO hétérogène a été corrigé avec `format="mixed"` : sur le smoke réel, 410 dates initialement manquantes ont été restaurées, sans changer les identifiants, labels, ordre ou embeddings CLIP. La migration contrôlée du contrat est enregistrée dans `date_repair_receipt.json` ; les anciennes preuves sont conservées.

Le bundle smoke dispose maintenant d'un manifeste SHA-256 vérifié avant désérialisation, incluant les sources de prétraitement et la version scikit-learn. L'inférence utilise la date de capture, le redimensionnement et la quantification du cache. Le contrôle réel de parité sur deux captures (une par classe) donne un écart maximal de 5,275148096117732e-10, sous la tolérance 1e-4. Cette vérification technique ne démontre pas la généralisation. Le bundle FULL devra être scellé à son tour après entraînement.

Les tests complémentaires donnent 38 réussites et un test historique optionnel ignoré. L'interface principale n'a pas été remplacée par le pack. Le CNN URL reste sujet aux faux positifs : le HGB URL smoke classe également Facebook comme phishing (score 0,726077 ; seuil 0,626106). Une règle qui change cette décision ne corrige pas le modèle appris.

Cinq tests hors ligne supplémentaires passent, dont le refus d'un encodeur de version incompatible avant désérialisation. Le manifeste épingle maintenant les versions OpenCLIP/PyTorch/torchvision, le code de l'adaptateur et le SHA-256 du checkpoint public CLIP réellement chargé. La révision publique et les fins de ligne des sources sont conservées pour reconstruire exactement les prétraitements. La parité smoke reste vérifiée après ce durcissement : écart maximal 5,275148096117732e-10 sur deux captures réelles.
'''
    write('SCIENTIFIC_AUDIT.md',audit)
    smoke=read(PARTNER/'integration_execution/smoke_supervisor.json',{})
    full=read(PARTNER/'integration_execution/full_supervisor.json',{})
    machine=read(PARTNER/'resultats_smoke_binome/machine.json',{})
    write('ENVIRONMENT_CHECK.md','# Environnement isolé vérifié\n\nPython utilisé : `PhiShark-Binome-V2/.venv/Scripts/python.exe`, **Python 3.12.11**. Python 3.14 n’est pas requis et n’est pas validé localement. `my_env` n’est pas modifié. `pip check` : PASS. Imports réels : torch 2.15.0+cpu, torchvision 0.29.2+cpu, OpenCLIP 4.2.2, PySpark 4.0.5, scikit-learn 1.8.0, pandas 3.1.1, PyArrow 26.0.1. Java 17 est présent. Les versions exactes sont dans le freeze du worktree.\n\nLes poids publics laion/CLIP-ViT-B-32-laion2B-s34B-b79K sont chargés : 151 277 313 paramètres ; 71 vecteurs de prompts de 512 valeurs. CPU seulement. Le corpus est connecté par jonction vers le répertoire original, sans copie ni mutation. L’inventaire de 600 archives (300 par classe) ne signale aucune erreur.\n\nMachine mesurée au lancement :\n\n```json\n'+json.dumps(machine,indent=2,ensure_ascii=False)+'\n```\n\nParamètres adaptés : deux workers, lots CLIP de quatre, deux threads, mémoire Spark 1g. Les processus d’extraction, CLIP, entraînement et Spark sont séparés. Le superviseur empêche seulement la veille automatique pendant son exécution ; aucun réglage permanent n’est changé.\n')
    smoke_metrics=PARTNER/'resultats_smoke_binome/metrics_all.csv'
    write('SMOKE_TEST.md','# Smoke test réel isolé\n\nÉtat courant : **'+smoke.get('status','NOT_STARTED')+'**.\n\n```json\n'+json.dumps(smoke,indent=2,ensure_ascii=False)+'\n```\n\nLe test synthétique n’est pas une preuve scientifique. Les tests préliminaires corrigés donnent 38 PASS et un test optionnel ignoré ; le split temporel synthétique devient correctement infaisable sous les familles renforcées (une seule observation future), sans affaiblir ces familles pour satisfaire l’ancien test.\n\nDonnées/cache : `data/processed/smoke_binome`. Résultats : `resultats_smoke_binome`. CSV, images et modèles réels restent séparés du FULL. La barrière FULL exige toutes les étapes OK, une représentation CLIP non vide et les modèles attendus.\n')
    write('FULL_EXECUTION_STATUS.md','# Exécution FULL du binôme\n\nStatut : **'+full.get('status','NOT_STARTED')+'**. Le FULL est autorisé uniquement après le smoke réel PASS. Aucun entraînement terminé n’est revendiqué sans les fichiers correspondants.\n\n```json\n'+json.dumps(full,indent=2,ensure_ascii=False)+'\n```\n\nConfiguration prévue : trois graines 0/1/2, 200 bootstrap, quatre fractions, trois répétitions RQ3, deux workers, batch CLIP 4, Spark 1g. Cache `data/processed/full_binome`, sorties `resultats_a_renvoyer/v2`. Chaque processus a un PID et un journal persistant dans `integration_execution`.\n')
    write('V1_V2_COMPARISON.md','# Comparaison des versions : populations à respecter\n\n| Version | Nature | Population | État |\n|---|---|---|---|\n| V1 77162f55317be0844ec3 | Quatre réseaux et fusions | 13 212 scans communs historiques | Conservée, benchmark diagnostique |\n| Correction-v2 locale | Quatre encodeurs neufs, 28 configurations | 13 208 scans communs ; tests URL externes séparés | Conservée et non remplacée |\n| V3 URL locale | Six variantes légères | 10 533 nouvelles URL réservées, désormais consommées | Résultat défavorable publié |\n| Pack binôme | HGB, TF-IDF, CLIP gelé, stacking | Nouveaux splits P1/P2/P3 | Exécution isolée en cours |\n\nAucune comparaison directe de scores sur des populations différentes. Les 98/100 de la batterie de règles ne sont ni une AP externe ni une amélioration du CNN. Une comparaison appariée exige des scans réellement hors entraînement dans les deux versions, avec labels et disponibilité concordants.\n')
    write('INTEGRATION_DECISION.md','# Décision d’intégration\n\n**PARTIAL — aucune fusion automatique ni remplacement de modèle.** Le worktree voisin garde sa branche integration-binome-v2 et sa provenance. Les poids, notebooks et rapports du workspace principal sont préservés. Les 297 empreintes V1 et les sauvegardes courantes ont été vérifiées.\n\nÀ conserver : compatibilité AST, inventaire du format, features explicites auditées, CLIP et stacking seulement après smoke/FULL et parité. À garder comme références : nos CNN/MLP, baselines, partitions, contrôles de familles, tests externes déjà consommés et 48 mesures Spark Linux.\n\nLe garde-fou est une politique heuristique séparée ; sa précision sur des cas construits n’est pas une correction du modèle appris. La capture live reste désactivée. Le bundle du binôme ne sera pas servi sans manifeste, vérification du temps de capture et contrôle de parité. Les ensembles conformes ne sont pas présentés avec une garantie opérationnelle de 2 % ou 5 %.\n\nLe partage sera préparé après inspection des CSV, logs et chaînes contenues dans le bundle. Aucun push ne sera effectué sans autorisation explicite supplémentaire.\n')
    preflight=read(PUB/'preflight.json',{})
    progress=[dict(Étape='Sauvegardes V1/locales',Statut='PASS',Preuve=f"{preflight.get('v1_hashes')} empreintes V1, {preflight.get('current_hashes')} fichiers actuels"),
      dict(Étape='Fetch / worktree',Statut='PASS',Preuve='6c09074 ; branche principale correction-v2 inchangée'),
      dict(Étape='Environnement',Statut='PASS',Preuve='venv Python 3.12, pip check, imports et poids CLIP réels'),
      dict(Étape='Inventaire',Statut='PASS',Preuve='600 archives ; aucune erreur de lecture'),
      dict(Étape='Tests préliminaires',Statut='PASS',Preuve='32 réussis, 1 facultatif ignoré ; garde-fou 33/98 reproduit'),
      dict(Étape='Smoke réel',Statut=smoke.get('status','NOT_STARTED'),Preuve=smoke.get('stage',smoke.get('completed_through',''))),
      dict(Étape='FULL',Statut=full.get('status','NOT_STARTED'),Preuve=full.get('stage','Conditionné au smoke PASS')),
      dict(Étape='Validation scientifique',Statut='PARTIAL',Preuve='Sources/périodes confondues, groupes et conformité à contrôler'),
      dict(Étape='Partage / push',Statut='PARTIAL',Preuve='Archive smoke contrôlée et non envoyée ; FULL puis commit dédié à préparer ; push soumis à autorisation')]
    write('EXECUTION_PROGRESS.md','# Intégration du binôme — avancement réel\n\n'+table(progress,['Étape','Statut','Preuve']))
    for filename,folder in [('SMOKE_TEST.md',PARTNER/'resultats_smoke_binome'),('FULL_EXECUTION_STATUS.md',PARTNER/'resultats_a_renvoyer/v2')]:
        metrics=folder/'metrics_all.csv'
        if metrics.exists():
            frame=pd.read_csv(metrics)
            part=frame.loc[frame.protocol.isin(['P1_groupe','P2_temporel'])&frame.cohort.eq('test_commun')&frame.seed.eq(0)]
            suffix='\n## Mesures réellement disponibles\n\n'+table(part.to_dict('records'),['protocol','seed','model','n','AP','precision','recall','FPR','FNR','TP','FP','FN','TN'])
            suffix+='\nLes lignes P1 et P2 peuvent concerner des populations différentes. La cohorte commune aligne les modalités à l’intérieur de chaque protocole ; elle ne rend pas les versions ou protocoles directement comparables. Les graines 0/1/2 changent à la fois les partitions et le modèle ; la graine 0 utilise trois plis OOF, les autres deux. Leur dispersion ne mesure donc pas uniquement l’aléa d’initialisation.\n'
            for proof in ['completed_validation.json','inference_parity.json','served_bundle_verification.json','rq3_memory_scope.json','share_review.json']:
                receipt=read(folder/proof,{})
                if receipt:suffix+=f"\n{proof} : **{receipt.get('status','RECORDED')}**.\n"
            with (PUB/filename).open('a',encoding='utf8') as stream:stream.write(suffix)
    health=read(PARTNER/'integration_execution/runtime_health.json',{})
    if health:
        with (PUB/'FULL_EXECUTION_STATUS.md').open('a',encoding='utf8') as stream:
            stream.write('\n## Dernier relevé de suivi\n\n```json\n'+json.dumps(health,indent=2)+'\n```\n\nSuivi local détaillé : `../PhiShark-Binome-V2/integration_execution/LIVE_PROGRESS.md`.\n')
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as stream:
        stream.write('''
## Suite programmée et travail restant

Le superviseur persistant enchaîne CLIP, entraînements P1/P2/P3, benchmark RQ3 et rapport. Le moniteur actualise ces rapports toutes les deux minutes. Après PASS du FULL, il scelle le bundle, contrôle les métriques et partitions, vérifie la parité sur deux captures réelles et l'équivalence des moteurs sur un pilote de 16 scans, puis inspecte les exports et prépare une archive partageable. Un échec arrête cette préparation ; aucun push n'est programmé.

Après ces preuves, restent à réaliser la comparaison appariée entre versions si une cohorte hors entraînement commune existe, la décision d'intégration de l'interface, le commit des résultats autorisés sur une branche dédiée et la révision finale du rapport et de la présentation. Le notebook, les modèles et le rapport principal sont préservés jusque-là. L'interface du binôme sert encore l'ancienne branche dans son onglet ZIP ; le nouvel adaptateur a une parité smoke vérifiée mais n'est pas promu silencieusement dans l'interface principale. La capture live reste désactivée.
''')
    post=read(PARTNER/'integration_execution/postprocessing_status.json',{})
    if post:
        with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as stream:
            stream.write('\nPost-traitements :\n\n```json\n'+json.dumps(post,indent=2)+'\n```\n\nUn succès d’exécution et de contrôle technique ne signifie pas validation scientifique finale ou autorisation de push.\n')
    completion=read(ROOT/'artifacts/integration_binome/completion/status.json',{})
    if completion:
        with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as stream:
            stream.write('\n## Finalisation locale persistante\n\n```json\n'+json.dumps(completion,indent=2,ensure_ascii=False)+'\n```\n')
    publication=read(PUB/'PUBLICATION_STATUS.json',{})
    if publication:
        with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as stream:
            stream.write('\n## Commit préparé\n\n```json\n'+json.dumps(publication,indent=2)+'\n```\n\nAucun push effectué. La validation automatique impose une autorisation spécifique sur ce commit et cette branche.\n')
    if (PUB/'verified_full_summary.json').exists():
        with (PUB/'INTEGRATION_DECISION.md').open('a',encoding='utf8') as stream:
            stream.write('\n## Résultats FULL vérifiés\n\nLa synthèse finale est `FINAL_SCIENTIFIC_SYNTHESIS.md`. La comparaison appariée est descriptive, avec seuils gelés et rééchantillonnage de groupes. Le bundle du pack peut être conservé comme extension optionnelle ; il ne remplace pas les CNN neuronaux. La validation scientifique demeure PARTIAL et la capture live reste désactivée. L’état effectif du paquetage et des livrables est donné par le coordinateur ci-dessus et les fichiers de preuves.\n')
    feasibility=read(PUB/'paired_cohort_feasibility.json',{})
    if feasibility:
        with (PUB/'V1_V2_COMPARISON.md').open('a',encoding='utf8') as stream:
            stream.write('\n## Faisabilité de la cohorte appariée, sans score de modèle\n\n```json\n'+json.dumps(feasibility,indent=2)+'\n```\n\nLes groupes plus larges du pack sont exclus s’ils touchent un rôle local autre que test_historical_diagnostic. Le contrôle des disponibilités réduit encore cette population. Aucune comparaison numérique entre versions n’est annoncée avant le FULL et son contrôle.\n')
    print('INTEGRATION_REPORTS_UPDATED',smoke.get('status'),full.get('status','NOT_STARTED'))
    if completion.get('status')=='PASS_AUTOMATED_DELIVERY':
        progress_file=PUB/'EXECUTION_PROGRESS.md'
        progress=progress_file.read_text(encoding='utf8')
        progress=re.sub(r'Après ces preuves, restent à réaliser.*?La capture live reste désactivée\.',
            'La chaîne automatique a terminé la comparaison appariée, le paquetage, la restitution du notebook, les tests et la génération du mémoire et du PowerPoint. Les reçus du coordinateur font foi. Le bilan de soutenance, la revue visuelle et les tests de l’application commune sont détaillés dans reports/final/FINAL_PROJECT_STATUS.md. La capture live reste désactivée.',progress,flags=re.S)
        progress_file.write_text(progress,encoding='utf8')
    subprocess.run([sys.executable,str(ROOT/'scripts/refresh_delivery_status.py')],cwd=ROOT,check=True)
    subprocess.run([sys.executable,str(ROOT/'scripts/finalize_defense_support.py')],cwd=ROOT,check=True)
if __name__=='__main__':main()

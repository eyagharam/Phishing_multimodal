# Questions et réponses du jury — V2

Préparation complète : [60 questions-réponses](QUESTIONS_JURY_COMPLETES.md) et [guide en 25 chapitres](GUIDE_REVISION_COMPLET.md). Les tableaux FULL restent liés à leur protocole dans `reports/final/`.

## Pourquoi Facebook est-il encore mal classé ?

L’inférence est conforme au modèle, mais sa généralisation aux sites usuels reste insuffisante. La V2 réduit les faux positifs sur deux corpus externes sans résoudre ce cas. Je ne change ni le seuil ni le label après test ; une nouvelle correction exige développement représentatif et nouveau lot scellé.

## Pourquoi ne pas mettre Facebook en liste blanche ?

Cela corrigerait un exemple connu sans mesurer la généralisation, et pourrait accepter des pages ou locataires malveillants. Aucun contournement de ce type n’est ajouté.

## Pourquoi une baseline URL au lieu du CNN ?

TF-IDF caractères + régression logistique gagne le critère préenregistré de moyenne des trois AP validation. L’URL autonome utilise cette baseline ; le CNN neuf fournit toujours son embedding à la fusion. Les deux usages sont explicitement séparés.

## Pourquoi certains scores V2 baissent-ils ?

Les familles et la composition changent ; V1 avait 280 paires proches traversant les rôles. Le développement URL est aussi enrichi. Une baisse sur l’ancien test n’invalide pas automatiquement la méthode et ne prouve pas une cause unique. Les comparaisons contrôlées séparent une partie de ces effets.

## Les objectifs FPR≤5 % et rappel≥90 % sont-ils atteints ?

Non conjointement. Le seuil gelé contrôle les faux positifs sur calibration au prix du rappel ; il ne garantit pas le même FPR sur test. Les autres politiques et leurs erreurs sont publiées.

## Les 28 configurations sont-elles 28 réseaux entraînés ?

Non : quatre encodeurs, deux fusions centrales, et 11 sous-ensembles avec deux têtes/méthodes. Les encodeurs sont gelés et partagés. Une moyenne pondérée constitue un supplément.

## Avez-vous validé la fusion sur les données externes ?

Non. UCI et le sous-échantillon Phresh n’offrent ici que les URL exploitables pour l’expérience. Aucun HTML, screenshot ou JSON fictif n’est fabriqué. La validation externe à quatre modalités reste BLOCKED_DATA.

## Le bootstrap suffit-il à la reproductibilité ?

Il quantifie l’incertitude de population conditionnelle aux checkpoints, avec 500 rééchantillonnages groupés. Une seule graine profonde ne mesure pas la variabilité d’entraînement. Les deux graines temporelles classiques ne remplacent pas ces répétitions.

## Une page 404 est-elle bénigne ?

Son contenu capturé peut être indisponible tout en appartenant à une URL annotée phishing. Je sépare réputation et contenu, j’analyse cette strate et je priorise la revue humaine sans relabel automatique.

## La généralisation temporelle est-elle résolue ?

Non : deux fenêtres purgées et deux graines comparent trois modalités classiques et leur moyenne. Elles se chevauchent et les dates restent à clarifier. Les quatre encodeurs temporels et M2 futur ne sont pas validés.

## Spark est-il distribué ?

Le benchmark réel est local Linux, avec 48 mesures et un seul CPU. La JVM est séparée ; aucun cluster multi-exécuteurs n’a été testé.

## Quel protocole final recommandez-vous ?

Collecte croisant classes, périodes, sources, plateformes et capture, labels revus indépendamment, familles purgées, puis lot jamais consulté. Modèles, features, calibration et seuils sont gelés avant son ouverture unique. Les tests actuels sont désormais consommés.


## Que démontre la nouvelle étude V3 ?

Six variantes sont comparées sur quatre validations, puis le candidat gelé est évalué sur 10 533 nouveaux domaines/observations réservés. Le candidat sélectionné whole_natural a une AP de 0,937169 contre 0,943440 pour V2. L’intervalle de différence d’AP est négatif. À leurs seuils gelés, V3 évite 56 FP mais ajoute 361 FN ; Google est prédit bénin, Facebook reste FP. Ce n’est pas une amélioration universelle. Les deux variantes structurées atteignent la limite du solveur et ne sont pas présentées comme optimisations convergées.

## Pourquoi peut-on soutenir un projet qui conserve des erreurs ?

Un travail académique doit définir une question, exécuter une méthode reproductible, comparer les modèles, analyser les erreurs et circonscrire ses conclusions. Les résultats négatifs sont une contribution lorsqu’ils sont traçables. Cela ne permet pas de vendre le prototype comme détecteur de sécurité validé.

## Que reste-t-il avant un vrai déploiement ?

Collecte prospective équilibrée et annotée indépendamment, captures externes compatibles à quatre modalités, contrôle des familles, répétitions profondes, politique FP/FN préenregistrée et nouveau lot scellé. Aucun label n’est corrigé automatiquement à partir d’un score ou d’une page 404.

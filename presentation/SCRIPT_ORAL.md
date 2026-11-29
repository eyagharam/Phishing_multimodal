# Script oral final — 15 minutes maximum, démonstration comprise

Budget : 12 minutes de parole, 2 minutes de démonstration, 1 minute de marge. Le débit de parole doit être vérifié par répétition réelle. Les deux ZIP sont déjà préparés ; aucun entraînement pendant l’oral.

## 1. Détection multimodale du phishing — 00:00 à 00:25

Nous présentons PhiShark2026, une étude de détection du phishing par quatre modalités. L’objectif est de mesurer la contribution de leur fusion, le compromis entre erreurs et les limites de généralisation. Le travail comprend le pipeline de données, les modèles, les expériences, une interface locale et un audit critique. Nous distinguons systématiquement les résultats exécutés des validations encore ouvertes. La démonstration est incluse dans ces quinze minutes.

## 2. Détecter une attaque avec des preuves incomplètes — 00:25 à 01:25

Une URL seule ne décrit pas nécessairement ce que la page affiche. Le HTML peut contenir des indices textuels, l’image des indices visuels et les mesures techniques un contexte complémentaire. Une capture peut aussi manquer ou montrer une page d’erreur. Notre problématique est donc la complémentarité des preuves, et pas uniquement la maximisation d’une accuracy. Nous posons trois questions : la fusion aide-t-elle, résiste-t-elle à des périodes nouvelles, et quel est son coût de traitement ? Les études de Vulfin et CrossPhire motivent les fusions ; Aljofey justifie aussi une baseline classique.

## 3. 67 502 scans, une qualité à auditer — 01:25 à 02:25

Nous réutilisons le corpus original sans visiter les sites. Une archive reste en quarantaine pour incohérence d’intégrité. Le point critique est la confusion parfaite entre source et classe : certains modèles peuvent apprendre les conditions de collecte. Nous examinons donc statuts HTTP, captures uniformes, valeurs manquantes et dates. Une page 404 n’est pas relabellisée automatiquement : réputation de l’URL et contenu capturé sont deux objets différents. Cette analyse explique pourquoi un excellent score de validation interne ne suffit pas à certifier la fiabilité sur de nouveaux sites.

## 4. CRISP-DM : préparer avant d’apprendre — 02:25 à 03:40

La démarche CRISP-DM commence par la compréhension du problème et des données. La préparation ferme les identités de sites, locataires et contenus contrôlés, puis les collisions après encodage. En V2, 1653 paires proches vérifiées sont réunies. Une première tentative traversée par des familles a été disqualifiée. Les cinq rôles séparent apprentissage des encodeurs, apprentissage de la fusion, sélection, seuils et évaluation. Les vocabulaires et scalers voient seulement leur train autorisé. Le test historique déjà consulté reste diagnostique ; les nouveaux tests externes sont ouverts après gel.

## 5. Quatre encodeurs, quatre embeddings de 32 valeurs — 03:40 à 04:55

Le CNN URL apprend des motifs locaux de caractères ; le CNN HTML des motifs de tokens du texte visible. Le pooling masqué évite que le padding devienne une preuve. Le petit CNN image traite le screenshot global. Le MLP technique reçoit les valeurs imputées et normalisées ainsi que les masques. Chaque branche fournit 32 valeurs. Les checkpoints sont choisis sur validation avec early stopping. La baseline TF-IDF/logistique de l’URL autonome reste distincte du CNN utilisé par la fusion. Les contraintes matérielles sont documentées ; une étude CLIP gelée distincte est présentée ensuite, avec ses propres têtes et partitions.

## 6. Fusion centrale et ablation : 28 configurations — 04:55 à 06:00

M1 combine les scores disponibles à poids égaux. M2 exploite les représentations intermédiaires et les masques. Nous étudions aussi les six paires, quatre triplets et le quadruplet, chacun par moyenne et régression logistique sur embeddings. Les 22 variantes ne sont pas 22 nouveaux CNN : elles partagent les encodeurs gelés. Une moyenne pondérée est une étude supplémentaire. Une modalité absente n’est jamais remplacée par un faux HTML ou screenshot ; sa présence est explicite et l’absence de toute preuve mène à une abstention.

## 7. RQ1 · La fusion apporte un signal complémentaire — 06:00 à 07:20

Sur les mêmes observations, M1 obtient une AP de 0.9533 et M2 de 0.9649. Les quatre unimodaux ont des performances inférieures sur cette cohorte. L’image seule est faible, et nous conservons ce résultat. AP mesure le classement, indépendamment du seuil ; elle ne donne pas le nombre de fausses alertes en exploitation. Les intervalles rééchantillonnent des groupes entiers et restent conditionnels aux checkpoints. Une seule graine profonde ne décrit pas toute la variabilité d’entraînement. Les chiffres V1 restent dans le rapport, sur leur population et leur protocole propres.

## 8. Ajouter une modalité ne garantit pas un gain — 07:20 à 08:15

Nous comparons ici URL et HTML, puis l’ajout de technique et d’image, avec deux méthodes de fusion. Le gain dépend de la tête et de la qualité du signal. Un faible CNN image peut ajouter du bruit. Les 28 configurations sont publiées ; l’ancien test ne choisit pas rétroactivement un gagnant final. Cette étude apporte une réponse interne à RQ1, pas une garantie que quatre modalités seront toujours meilleures que trois. La validation externe de la fusion exige de vraies captures compatibles.

## 9. Étude complémentaire : CLIP et stacking — 08:15 à 09:40

Le pack complémentaire associe des modèles explicites à un encodeur CLIP préentraîné gelé. Il ne remplace pas les quatre encodeurs neuronaux présentés avant. Les têtes sont entraînées sur PhiShark et le stacking apprend sur scores hors-pli, avec prétraitements réappris dans chaque pli. Ce graphique compare uniquement les modalités sur la cohorte commune P1 de ce pack. Les chiffres ne se comparent pas directement aux diapositives précédentes, dont la population et le protocole diffèrent. Une comparaison appariée entre versions est documentée dans le mémoire, sans réajuster de seuil. Les règles URL restent séparées des modèles appris ; les 98 cas réussis sur 100 ne corrigent pas les poids du CNN.

## 10. RQ2 et RQ3 : des réponses au périmètre précis — 09:40 à 10:45

Le protocole complémentaire P2 entraîne avant août et teste de nouveaux groupes en août. Il change aussi de source bénigne : la baisse ou hausse ne peut être attribuée au temps seul. Les variables de popularité issues de novembre sont exclues. Pour RQ3, Python séquentiel, multiprocessing et Spark local exécutent une même extraction d’archives, sur quatre fractions et trois répétitions. L’écriture Parquet se fait sur le driver pour les trois moteurs et le démarrage JVM est séparé. Un pilote de seize scans vérifie l’égalité exacte des colonnes. Ce benchmark reste local et diffère des quarante-huit mesures tabulaires Linux antérieures. Les sources, matrices de confusion et limites figurent dans le rapport.

## 11. Démonstration locale · deux minutes — 10:45 à 12:45

Exécuter la démonstration décrite dans reports/v3/DEMONSTRATION_2_MINUTES.md. Les deux archives locales réelles sont préparées dans artifacts/v3/demo et les 28 scores sont vérifiés. Il s’agit d’illustrations choisies après évaluation, pas d’un nouveau benchmark. Si l’interface ralentit, montrer le HTML autonome et annoncer explicitement des résultats enregistrés. Garder le cas Facebook visible comme limite, sans changer le seuil pour la démonstration.

## 12. Contributions, limites et prochaine validation — 12:45 à 14:00

Les contributions sont la traçabilité du pipeline, l’étude de complémentarité multimodale, les diagnostics des biais et une évaluation qui conserve les résultats défavorables. Le projet fournit un livrable académique vérifiable ; il n’est pas certifié pour sécuriser des URL arbitraires. La suite prioritaire est une collecte croisant classes, sources, périodes et plateformes, avec de vraies captures et une revue humaine des contradictions. Le modèle, les features, la calibration et les seuils doivent être figés avant le prochain lot indépendant. Nous terminons sur cette distinction entre réalisation technique et niveau de preuve scientifique.


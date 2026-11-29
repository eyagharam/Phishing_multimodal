# Audit scientifique du pack du binôme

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

## Vérifications complémentaires exécutées

Le parsing ISO hétérogène a été corrigé avec `format="mixed"` : sur le smoke réel, 410 dates initialement manquantes ont été restaurées, sans changer les identifiants, labels, ordre ou embeddings CLIP. La migration contrôlée du contrat est enregistrée dans `date_repair_receipt.json` ; les anciennes preuves sont conservées.

Le bundle smoke dispose maintenant d'un manifeste SHA-256 vérifié avant désérialisation, incluant les sources de prétraitement et la version scikit-learn. L'inférence utilise la date de capture, le redimensionnement et la quantification du cache. Le contrôle réel de parité sur deux captures (une par classe) donne un écart maximal de 5,275148096117732e-10, sous la tolérance 1e-4. Cette vérification technique ne démontre pas la généralisation. Le bundle FULL devra être scellé à son tour après entraînement.

Les tests complémentaires donnent 38 réussites et un test historique optionnel ignoré. L'interface principale n'a pas été remplacée par le pack. Le CNN URL reste sujet aux faux positifs : le HGB URL smoke classe également Facebook comme phishing (score 0,726077 ; seuil 0,626106). Une règle qui change cette décision ne corrige pas le modèle appris.

Cinq tests hors ligne supplémentaires passent, dont le refus d'un encodeur de version incompatible avant désérialisation. Le manifeste épingle maintenant les versions OpenCLIP/PyTorch/torchvision, le code de l'adaptateur et le SHA-256 du checkpoint public CLIP réellement chargé. La révision publique et les fins de ligne des sources sont conservées pour reconstruire exactement les prétraitements. La parité smoke reste vérifiée après ce durcissement : écart maximal 5,275148096117732e-10 sur deux captures réelles.

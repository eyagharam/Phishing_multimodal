# Protocole de correction URL et finalisation — V3

V1 et V2 sont préservées. Les anciens tests sont consommés et servent uniquement au diagnostic. Aucun choix de modèle ou seuil ne sera fait à partir du nouveau test.

Le diagnostic linéaire décompose exactement le logit TF-IDF/logistique. Les variations d’adresse décrivent une sensibilité de représentation, sans attribuer de label à une adresse inventée et sans visite réseau.

Acquisition fixée avant scores : shards PhreshPhish natifs 0003, 0004 et 0005 de train et test, colonnes URL/label/date/identifiant uniquement. Écarter les identités de tout PhiShark, UCI et Phresh V2, plus les domaines de débogage connus. Grouper par domaine enregistré avec suffixes privés, préfixe URL encodé et identifiant natif. Le nouveau test natif exclut toutes les identités du développement. Ce sont des lots du même corpus externe, pas une collecte prospective ni une indépendance de source supplémentaire.

Développement : train V2 autorisé + nouveau train Phresh, sans ajouter les anciennes validations ou anciens tests au train. Quatre variantes légères TF-IDF/logistique : normalisation V2 ou retrait global du préfixe www de l’hôte, avec pondération des classes équilibrée ou naturelle. Comparaison additionnelle structurée hôte/chemin/mesures lexicales, si les coûts le permettent. Aucun domaine n’est explicitement favorisé.

Sélection : moyenne non pondérée des AP sur validations interne, UCI, Phresh V2 et nouvelle Phresh ; minimum AP en départage. Le nouveau Phresh train est partagé par groupes fixes 70/15/15 en train/validation/calibration. Seuil URL : maximum des seuils FPR≤5 % calculés séparément sur les calibrations externes, avec rappel publié et objectif conjoint NON_ATTAINED si nécessaire. Calibration probabiliste distincte des seuils. Gel des modèles, sources, identités et seuils avant ouverture unique du nouveau test.

Pas de nouveaux entraînements HTML/image/technique sans justification. Les quatre encodeurs et les 28 configurations V2 restent la contribution multimodale évaluée. Une éventuelle amélioration URL autonome ne sera pas présentée comme une amélioration des fusions. Les captures externes à quatre modalités restent nécessaires pour cette validation.

Supports : rapport LaTeX complet, présentation principale de 12 diapositives pour 12 minutes de parole et 2 minutes de démonstration, avec une minute de marge. Annexes séparées et réponses du jury. Résultats défavorables conservés ; aucune whitelist, aucun changement automatique de labels, aucune capture fictive.

# Complément critique aligné sur les références du sujet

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

# Diagnostic du CNN URL après le cas Facebook

**Mise à jour V2 — 28 novembre 2026 :** le diagnostic V1 ci-dessous est conservé. Quatre encodeurs et les fusions V2 ont été réentraînés. La baseline URL autonome choisie sur trois validations obtient AP 0,8931 sur UCI et 0,9506 sur PhreshPhish, avec rappel limité au seuil gelé. Facebook reste un faux positif (score 0,899218, seuil 0,661270), ainsi que Google ; aucune whitelist ni correction opportuniste du seuil n’est ajoutée. Le problème n’est donc pas déclaré résolu. Voir [l’analyse V2](v2/SCIENTIFIC_V2_SYNTHESIS.md).

## Constats reproduits

L’adresse saisie par l’utilisateur `https://www.facebook.com/` donne un score brut de **0.938818**, pour un seuil historique de **0.152665**. Le modèle prédit phishing. Cette sortie ne démontre pas que Facebook est un site de phishing.

Le CNN URL a **41.14 % de faux positifs** sur le test historique commun : 2743 URLs annotées bénignes signalées sur 6668. Son rappel est 96.81 %. Ces valeurs étaient déjà dans le tableau des modèles. Les bonnes AP de fusion ne valident pas l’URL seule.

## Vérification technique

Les empreintes des poids et des prétraitements sont valides. 24 prédictions réparties entre les partitions sont recalculées avec un écart absolu maximal de 7.45e-09 par rapport au registre du FULL. Le label factice d’inférence n’entre pas dans le calcul du réseau. Le même encodage et le même checkpoint sont employés.

Le protocole HTTP/HTTPS est retiré conformément à l’entraînement. Les variantes avec et sans slash final sont équivalentes. Aucun caractère de l’entrée Facebook n’est inconnu du vocabulaire. Ces contrôles ne montrent pas une panne de chargement ou un vocabulaire incompatible. Ils ne certifient pas la validité scientifique de l’apprentissage.

## Causes établies et hypothèses

- Établi : le point de fonctionnement historique du CNN URL accepte beaucoup de faux positifs en contrepartie d’un rappel élevé.
- Établi : le score Facebook dépasse aussi 0,5. Remplacer arbitrairement le seuil par 0,5 ne corrigerait donc pas ce cas.
- Établi dans l’audit du corpus : confusion source/classe et déséquilibres temporels. Un bon résultat interne ne suffit pas pour les adresses usuelles hors benchmark.
- Hypothèses : raccourcis lexicaux, représentativité insuffisante des sites bénins et changement de distribution. Les sondes présentes ne permettent pas d’attribuer causalement le score à un token ou à une source précise.

## Étude des seuils, sans modification du modèle servi

Des budgets de FPR de 1 %, 5 % et 10 % sont examinés uniquement sur calibration. Pour chacun, le seuil minimal atteignant le budget sur cette partition est calculé, puis les sorties test sont rapportées à titre diagnostique. Aucun seuil n’est choisi à partir du test ou de Facebook et aucun n’est déployé automatiquement.

| Budget FPR calibration | Seuil | Rappel calibration | FPR test historique | Rappel test historique |
|---:|---:|---:|---:|---:|
| 1% | 0.999264 | 14.11% | 0.43% | 18.97% |
| 5% | 0.995854 | 29.73% | 1.60% | 34.64% |
| 10% | 0.983686 | 41.80% | 2.99% | 47.66% |

Les budgets de calibration ne garantissent pas le même FPR sur test. Le test étudié est celui du registre complet U1, distinct de la cohorte commune de 13 212 scans citée plus haut. Les intervalles de confiance et une validation nouvelle ne sont pas produits par cette étude exploratoire.

### Variations entre partitions au seuil historique

| Partition | Effectif | AP | FPR | Rappel phishing |
|---|---:|---:|---:|---:|
| calibration | 3371 | 0.744442 | 65.47% | 92.97% |
| test | 13439 | 0.904335 | 40.74% | 96.74% |
| train_encoder | 33367 | 0.985378 | 26.19% | 98.74% |
| validation | 6734 | 0.993029 | 9.65% | 98.34% |

Les scores de calibration sont recalculés avec le checkpoint figé, car cette partition n’est pas exportée dans le registre principal. Le maximum de F1 sur calibration reproduit celui du seuil historique. La chute entre validation et calibration montre que le choix de checkpoint sur validation ne garantit pas la stabilité du classement dans les autres groupes. La cause précise de cet écart de composition reste à étudier ; aucun label n’est changé.

## Correction apportée à l’interface

La classe est désormais présentée comme une prédiction expérimentale. Le taux historique de faux positifs est visible avant soumission. La barre suggérant une probabilité de danger est retirée. Le JSON indique explicitement que le verdict de sécurité et la calibration du score comme risque ne sont pas établis. La classe brute et le score ne sont pas maquillés.

## Travail nécessaire pour améliorer réellement le modèle

1. Constituer un jeu de développement externe annoté, comprenant sites bénins usuels, URLs racines, chemins variés et plateformes multi-locataires, ainsi que des phishing indépendants. Les adresses examinées ici sont des cas de débogage connus ; elles ne sont plus un test final vierge.
2. Préenregistrer les groupes indépendants, les coûts FP/FN et les budgets de FPR/rappel. Vérifier labels, doublons et biais avant d’apprendre.
3. Réentraîner et comparer U1 à une baseline URL légère sur les seules partitions autorisées ; mesurer les effets des composantes URL et des sources à features constantes.
4. Choisir modèle et point de fonctionnement sur développement/calibration uniquement ; vérifier ensuite le compromis sur un nouveau lot scellé, avec intervalles groupés.
5. Évaluer séparément URL seule et capture multimodale. Ajouter des preuves réelles peut aider, mais ne garantit pas de corriger un faux positif particulier.

**Bilan :** le défaut de généralisation de U1 n’est pas résolu par la correction d’affichage. Le prototype n’est pas validé comme détecteur de sécurité pour des URLs arbitraires. Aucune liste blanche et aucun changement opportuniste du seuil ne sont ajoutés.

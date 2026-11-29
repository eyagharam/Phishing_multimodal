# Pack v2.1 — réentraînement débiaisé (≈ 1 h à 1 h 30, sans nouvelle extraction ni CLIP)

**Objectif.** Le pack v2 a montré un fort biais de source (P3 : FPR ≈ 1 sur `benign_combined`
retirée, rappel 13–19 % sur `openphish` retirée). La v2.1 teste deux corrections, sur les **mêmes
caches** que l'exécution FULL v2 :

| Variant | Contenu |
|---|---|
| BASE | Pack v2 à l'identique (référence appariée), TEXT à vocabulaire public |
| REWEIGHT | Chaque (classe, source) pèse autant dans l'entraînement |
| DEBIAS_REWEIGHT | + retrait des caractéristiques qui identifient la source au sein d'une classe (sonde NMI ≥ 0,10, calculée sur le train de chaque protocole) |

Règle de service **annoncée avant mesure** : DEBIAS_REWEIGHT est exporté si son AP de *validation*
P1 est ≥ BASE − 0,01, sinon BASE. P2/P3 ne servent jamais à choisir.

Nouveautés exportées : modèle TEXT (vocabulaire limité aux termes présents dans ≥ 50 familles de
sites, aucun terme propre à une page), fusion complète avec TEXT, quantiles conformes par classe.

## Commandes

Dans le **même environnement Python que l'exécution FULL v2** (celui du worktree isolé) :

```powershell
git fetch
git switch version-finale
cd extensions\binome_v2
python scripts\v2\run_v21.py --cache "C:\chemin\vers\le\PHISHARK_V2_WORK_du_FULL" --out resultats_a_renvoyer\v21
```

`--cache` = le dossier `PHISHARK_V2_WORK` de l'exécution FULL v2, celui qui contient
`features.parquet` et `clip\`. Il n'est que **lu** ; le contrat de familles y est déjà appliqué
(groupes renforcés), `PHISHARK_IDENTITY_MAP` n'est pas nécessaire.

Essai rapide facultatif (≈ 5 min) : ajouter `--bootstrap 20` et vérifier que la dernière ligne
indique `terminé : OK`, puis relancer sans cette option dans un autre `--out`.

## Renvoyer

```powershell
git add extensions/binome_v2/resultats_a_renvoyer/v21
git commit -m "Résultats du pack v2.1"
git push
```

Contenu : `RESUME_v21.md`, métriques, comparaisons appariées, sonde de source (noms de
caractéristiques et scores uniquement), conformité par classe, bundle et manifeste scellés.
Aucune URL, aucun HTML, aucune image, aucun identifiant de scan. En cas d'échec,
renvoyer quand même `status_v21.json` et `run_v21.log`.

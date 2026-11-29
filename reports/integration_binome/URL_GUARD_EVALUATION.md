# Garde-fou et modèle : résultats distincts

La reproduction réelle confirme **33/100 pour U1 et 98/100 pour le système hybride** sur la batterie publique construite manuellement. Les poids U1 ne sont pas améliorés par ces règles. Les attendus de plusieurs catégories sont directement liés aux domaines et marques des listes : ce n’est pas un benchmark indépendant. Les usurpations construites ne sont pas une collection vérifiée de campagnes réelles.

| policy | n | covered | coverage | correct | abstentions | FP | FN |
|---|---|---|---|---|---|---|---|
| model_only | 100 | 100 | 1.0 | 33 | 0 | 67 | 0 |
| guard_only | 100 | 92 | 0.92 | 92 | 8 | 0 | 0 |
| guard_without_tranco | 100 | 71 | 0.71 | 71 | 29 | 0 | 0 |
| hybrid | 100 | 100 | 1.0 | 98 | 0 | 2 | 0 |
| hybrid_without_tranco | 100 | 100 | 1.0 | 79 | 0 | 21 | 0 |

La couverture est publiée pour le garde-fou seul ; les abstentions ne disparaissent pas du dénominateur global de phishing détectés. Le retrait Tranco conserve les listes officielles de marques : il ne signifie donc pas absence de toute connaissance externe. Dans les features du pack, le détecteur de marque est maintenant calculé sans Tranco, pour que URL / URL+POP soit une vraie ablation de popularité.

Un domaine reconnu produit la même règle pour des chemins très différents, sans analyser le contenu. Une compromission ou un contenu utilisateur non recensé peut donc être accepté. Le classement Tranco n’est pas une vérité terrain et sa liste de novembre est postérieure aux captures d’août. Aucune URL suspecte ni privée n’a été visitée.

# Robustesse et cas difficiles

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

Facebook reste un faux positif : ancien CNN 0,938818, V2 autonome ≈0,899218, V3 ≈0,860103, chacun avec son propre seuil gelé. Les cas Facebook/Google/GitHub et la batterie publique de 100 URL sont du débogage connu, pas un benchmark indépendant. Les ablations URL, masques, sous-ensembles et modalités manquantes documentent des associations ; elles ne prouvent pas une robustesse adversariale.

[Diagnostic réel V3](../v3/SCIENTIFIC_SYNTHESIS.md), [analyse URL](../URL_FALSE_POSITIVE_DIAGNOSIS.md), [règles du pack](../integration_binome/URL_GUARD_EVALUATION.md). Les pages 404 et indisponibles ne sont pas automatiquement relabellisées. Les contradictions vont à une revue humaine.


## Cas connus du pack FULL

| model | url | score | threshold | correct |
|---|---|---|---|---|
| URL | https://www.google.com/ | 0.515362 | 0.412544 | False |
| URL | https://www.facebook.com/ | 0.346842 | 0.412544 | True |
| URL | https://www.github.com/ | 0.335046 | 0.412544 | True |
| URL+POP | https://www.google.com/ | 0.021591 | 0.450289 | True |
| URL+POP | https://www.facebook.com/ | 0.009276 | 0.450289 | True |
| URL+POP | https://www.github.com/ | 0.007123 | 0.450289 | True |

Un cas corrigé ne démontre pas une généralisation globale. Les faux positifs restants ne sont pas masqués.
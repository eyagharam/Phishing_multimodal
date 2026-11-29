# Décision d’architecture finale

Actualisé en UTC : 2026-11-29T10:13:54.343550+00:00. Résultats FULL contrôlés : **PASS** ; validation scientifique : **PARTIAL**.

**Décision : architecture de recherche commune, moteurs et contrats séparés.** La V2 neuronale est la référence pédagogique de l’interface, sans prétention de champion opérationnel. Conserver CNN URL/HTML/image, MLP technique, moyenne et fusion d’embeddings, les 22 combinaisons et la baseline URL autonome sélectionnée sur validation. Conserver CLIP gelé et stacking du pack comme variante complémentaire après contrôle FULL. V3 reste une étude URL distincte, sans remplacement automatique de la V2.

Entrée → validation → sélection explicite de version → prétraitement/poids/seuils de cette version → scores et contributions → classe expérimentale. Le pont `src/companion_inference.py` lance `scripts/companion_worker.py` dans le Python isolé du pack. Les exceptions ne déclenchent aucun fallback de modèle. Une même interface présente URL, ZIP, exemples, résultats et architecture. Aucune concaténation de poids incompatibles.

Politique : scores bruts et seuils gelés, garde-fou informatif séparé, aucune garantie de sécurité. Les ensembles conformes restent une expérience du rapport ; aucun nouveau seuil d’abstention n’est inventé. Le choix d’architecture préserve provenance, coût, exigences Deep Learning et diagnostic ; il ne choisit pas un champion sur le test futur.

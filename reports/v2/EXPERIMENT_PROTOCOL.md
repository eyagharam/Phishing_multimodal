# Protocole V2 figé avant apprentissage

Référence V1 préservée ; aucun ancien checkpoint réattribué. Les groupes du test historique, étendus par les identités communes, restent exclusivement diagnostiques. Les autres groupes sont affectés aux quatre rôles de développement selon effectifs/classes, mois, plateforme et disponibilité ; aucun score n’intervient. Contraintes : source/classe indissociables ; grands groupes indivisibles et quotas imparfaits.

Les ensembles d’URL UCI sont groupés par domaine enregistré incluant les suffixes privés. Tous les sites historiques et cas de débogage connus sont exclus du corpus externe utilisé. Hash prédéfini : 60 % entraînement, 15 % validation, 10 % calibration, 15 % test externe scellé. Ce corpus de 2024 n’est ni une collecte prospective ni une validation de captures multimodales ; ses labels ne sont pas revérifiés en ligne.

Budget : 32 000 exemples externes au maximum dans l’apprentissage, choisis par ordre SHA des identifiants (aucune sélection par score). Validation et calibration externes sont conservées intégralement. TF-IDF caractères : 12 000 n-grammes maximum, C parmi 0.5 et 2.0 ; HGB lexical : 100 itérations, 15 feuilles. CNN V2 : embedding 24, convolutions masquées 3/5/7, pooling masqué, projection 32, dropout 0.3, AdamW 0.001, weight decay 0.01, 10 époques maximum, patience 2, graine 42, 2 threads.

Sélection U1 : moyenne non pondérée de l’AP validation interne et externe (puis minimum des deux en départage). Les diagnostics de raccourcis n’entrent pas dans les candidats. Aucune sélection sur calibration, test historique, test externe ou sondes Facebook. Les architectures unimodales apprennent seulement sur train_encoder ; les têtes multimodales seulement sur train_fusion. Seuils sur calibration uniquement : max-F1, FPR<=5 %, rappel>=90 %, coût FP=FN ; objectifs conjoints non garantis. La calibration probabiliste, si faite, utilisera une moitié de calibration groupée indépendante du choix du seuil.

Test externe ouvert une seule fois après manifestes de gel. Tout résultat défavorable est publié. Les contrôles HTML après encodage restent requis avant réentraînement de cette branche. Si une branche historique est réutilisée, elle demeure une référence V1 et ne doit pas devenir un encodeur V2 ayant vu ses nouvelles validations.

## Révision obligatoire avant validation finale

Les 1 653 paires multimodales proches vérifiées dans l’audit archivé sont réunies dans les composantes. La tentative préliminaire n’est pas un résultat V2 final. Tous les apprentissages sont repris depuis zéro. Les candidats HTML seuls ne sont pas considérés automatiquement comme vérifiés ou mal étiquetés.

## Révision URL motivée par la composition externe, avant ouverture des tests

UCI présente 100 % de racines HTTPS parmi ses bénins. PhreshPhish ajoute des URL profondes réelles, avec exclusion des domaines et préfixes encodés de tout PhiShark et de tout UCI. Les trois premiers shards natifs train/test sont un échantillon de convenance documenté. Le train natif est partagé par groupes en 70 % train_encoder / 15 % validation / 15 % calibration. Le test natif reste fermé et exclut tout groupe de développement. Aucun contenu HTML ou screenshot n’est fabriqué.

Les candidats URL sont réentraînés depuis zéro sur train interne + au plus 32 000 URL UCI d’apprentissage + le train Phresh retenu. La sélection utilise la moyenne non pondérée des AP des TROIS validations, puis leur minimum en départage. Les anciens candidats limités aux racines sont archivés. Pour la politique URL FPR≤5 %, le seuil est le maximum des seuils calculés séparément sur calibration UCI et Phresh, afin de respecter le budget sur chacune ; le rappel souhaité reste non garanti et NON_ATTAINED si nécessaire. Les autres politiques sont également calculées hors test. Les branches HTML, image et technique restent inchangées, car leurs données et partitions n’ont pas changé.

Le rééquilibrage est limité à la perte d’apprentissage URL : chaque strate label × racine/profondeur reçoit le même poids total, avec poids moyens égaux à un. Aucun exemple n’est supprimé ou dupliqué et aucun poids n’est appliqué aux métriques de validation, calibration ou test. Ce choix corrige une sous-représentation observée dans les métadonnées du train ; il est fixé avant les nouveaux fits. Le contrôle négatif recalcule ces poids à partir des labels mélangés, sans conserver des poids dérivés des vrais labels.

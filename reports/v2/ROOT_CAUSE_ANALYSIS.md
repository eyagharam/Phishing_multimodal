# Diagnostic de généralisation et correction scientifique de PhiShark2026

Le faux positif Facebook de V1 est reproduit par son checkpoint. L’URL seule V1 a 41,14 % de faux positifs sur le test commun. Son AP validation 0,9930, contre 0,7444 en calibration, ne s’explique pas par le seul seuil : AP est indépendante du seuil.

La composition des groupes diffère fortement : les plus grands groupes V1 ont 46 scans en train_encoder, 2 736 en validation et 1 402 en calibration. Les dérives KS/JS/PSI et différences standardisées sont publiées dans les CSV d’audit initiaux. Le classifieur adversarial groupé a produit des AUC instables (0,172 ; 0,855 ; 0,620) : il ne constitue pas une preuve stable d’un mécanisme unique. Les groupes massifs et la confusion source/classe limitent l’identification causale.

La correction porte sur les familles indépendantes, l’affectation par composition, le padding masqué, les baselines et le développement externe séparé. La tentative préliminaire présentant des traversées de familles est conservée mais disqualifiée. Aucune fraction causale des performances attribuable aux artefacts n’est inventée. Les diagnostics longueur/hôte/chemin/query, qualité et masques mesurent des associations. Dans ce corpus, prédire la source revient à prédire le label : ces deux facteurs ne peuvent pas être isolés par une simple précision de classification.

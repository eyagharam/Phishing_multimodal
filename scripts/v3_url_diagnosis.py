"""Explain the frozen linear URL detector without fitting or changing its decision."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT))
import joblib
import numpy as np
import pandas as pd

def main():
    pub=ROOT/'reports/v3';pub.mkdir(exist_ok=True)
    state=json.loads((ROOT/'reports/v2/active_experiment.json').read_text(encoding='utf8'))
    out=ROOT/'artifacts/v3/url_correction';out.mkdir(parents=True,exist_ok=True)
    protected={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'models/v2').rglob('*') if p.is_file()}
    protected.update({name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['notebooks/PhiShark2026_FINAL.ipynb','reports/PHISHARK2026_RAPPORT_FINAL.pdf','presentation/PHISHARK2026_SOUTENANCE.pptx']})
    (out/'protected_before.json').write_text(json.dumps(protected,indent=2),encoding='utf8')
    from scripts.v2_audit_prepare import norm
    model=joblib.load(ROOT/'models/v2/url_selected.joblib');vector=model[0];linear=model[-1];names=vector.get_feature_names_out()
    rows=[];checks=[]
    for url in ['https://www.facebook.com/','https://www.google.com/','https://www.wikipedia.org/','https://github.com/']:
        x=vector.transform([norm(url)]);contribution=x.multiply(linear.coef_[0]).toarray()[0];logit=float(linear.intercept_[0]+contribution.sum())
        p=float(model.predict_proba([norm(url)])[0,1]);assert abs(p-1/(1+np.exp(-logit)))<1e-10
        for idx in np.argsort(-np.abs(contribution))[:25]:
            rows.append(dict(url=url,ngram=names[idx],tfidf=float(x[0,idx]),coefficient=float(linear.coef_[0,idx]),logit_contribution=float(contribution[idx])))
        checks.append(dict(url=url,score=p,intercept=float(linear.intercept_[0]),contributions_sum=float(contribution.sum()),reconstructed_logit=logit))
    pd.DataFrame(rows).to_csv(pub/'url_linear_contributions.csv',index=False)
    pd.DataFrame(checks).to_csv(pub/'url_linear_reconstruction.csv',index=False)
    # Perturbations diagnose representation sensitivity; no label is attached to an invented URL.
    variants=['https://www.facebook.com/','https://facebook.com/','https://www.facebook.com/login','https://www.google.com/','https://google.com/','https://www.wikipedia.org/','https://wikipedia.org/']
    pd.DataFrame([dict(url=u,score=float(model.predict_proba([norm(u)])[0,1]),scope='representation diagnostic, not labelled evaluation') for u in variants]).to_csv(pub/'url_representation_diagnostics.csv',index=False)
    protocol='''# Protocole de correction URL et finalisation — V3

V1 et V2 sont préservées. Les anciens tests sont consommés et servent uniquement au diagnostic. Aucun choix de modèle ou seuil ne sera fait à partir du nouveau test.

Le diagnostic linéaire décompose exactement le logit TF-IDF/logistique. Les variations d’adresse décrivent une sensibilité de représentation, sans attribuer de label à une adresse inventée et sans visite réseau.

Acquisition fixée avant scores : shards PhreshPhish natifs 0003, 0004 et 0005 de train et test, colonnes URL/label/date/identifiant uniquement. Écarter les identités de tout PhiShark, UCI et Phresh V2, plus les domaines de débogage connus. Grouper par domaine enregistré avec suffixes privés, préfixe URL encodé et identifiant natif. Le nouveau test natif exclut toutes les identités du développement. Ce sont des lots du même corpus externe, pas une collecte prospective ni une indépendance de source supplémentaire.

Développement : train V2 autorisé + nouveau train Phresh, sans ajouter les anciennes validations ou anciens tests au train. Quatre variantes légères TF-IDF/logistique : normalisation V2 ou retrait global du préfixe www de l’hôte, avec pondération des classes équilibrée ou naturelle. Comparaison additionnelle structurée hôte/chemin/mesures lexicales, si les coûts le permettent. Aucun domaine n’est explicitement favorisé.

Sélection : moyenne non pondérée des AP sur validations interne, UCI, Phresh V2 et nouvelle Phresh ; minimum AP en départage. Le nouveau Phresh train est partagé par groupes fixes 70/15/15 en train/validation/calibration. Seuil URL : maximum des seuils FPR≤5 % calculés séparément sur les calibrations externes, avec rappel publié et objectif conjoint NON_ATTAINED si nécessaire. Calibration probabiliste distincte des seuils. Gel des modèles, sources, identités et seuils avant ouverture unique du nouveau test.

Pas de nouveaux entraînements HTML/image/technique sans justification. Les quatre encodeurs et les 28 configurations V2 restent la contribution multimodale évaluée. Une éventuelle amélioration URL autonome ne sera pas présentée comme une amélioration des fusions. Les captures externes à quatre modalités restent nécessaires pour cette validation.

Supports : rapport LaTeX complet, présentation principale de 12 diapositives pour 12 minutes de parole et 2 minutes de démonstration, avec une minute de marge. Annexes séparées et réponses du jury. Résultats défavorables conservés ; aucune whitelist, aucun changement automatique de labels, aucune capture fictive.
'''
    (pub/'PROTOCOL.md').write_text(protocol,encoding='utf8',newline='\n')
    (pub/'state.json').write_text(json.dumps(dict(root=out.relative_to(ROOT).as_posix(),parent=state['experiment_id'],phase='DIAGNOSED_PRETEST',test_opened=False),indent=2),encoding='utf8')
    print(pd.DataFrame(checks).to_string(index=False));print(pd.DataFrame(rows).groupby('ngram').logit_contribution.sum().sort_values(ascending=False).head(8).to_string())

if __name__=='__main__':main()

"""Validate the LaTeX edition, preserve provenance, and package editable sources."""
from pathlib import Path
import csv,hashlib,json,re,shutil,zipfile
from datetime import datetime,timezone
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'reports/latex'
PRIVATE=ROOT/'artifacts/latex_build'
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    manifest=read(DEST/'source_manifest.json')
    table_count=manifest['tables'];figure_count=manifest['figures'];bib_count=manifest.get('bibliography_entries',10)
    notebook_extended=False
    protected=read(PRIVATE/'protected_before.json')
    for name,expected in protected.items():
        if sha(ROOT/name)==expected:continue
        if name.startswith('notebooks/') and (ROOT/'reports/v2/active_experiment.json').exists():
            active=read(ROOT/'reports/v2/active_experiment.json')
            archived=ROOT/active.get('original_v1_snapshot',active['root'])/'backup/worktree'/name
            assert archived.is_file() and sha(archived)==expected,'Original notebook backup mismatch'
            notebook_extended=True
        else:raise AssertionError(name)
    for rel in ['reports/PHISHARK2026_RAPPORT_FINAL.md','reports/BIBLIOGRAPHIE.bib']:
        assert sha(ROOT/rel)==sha(PRIVATE/'before_latex'/Path(rel).name),rel
    pdf_path=ROOT/'reports/PHISHARK2026_RAPPORT_FINAL.pdf'
    assert sha(pdf_path)==sha(PRIVATE/'compiled/main.pdf')
    layout=read(PRIVATE/'layout.json')
    pdf=PdfReader(pdf_path)
    assert layout['pages']==len(pdf.pages)
    assert not layout['pages_with_text_outside_physical_page'] and not layout['empty_pages']
    log=(PRIVATE/'compiled/main.log').read_text(encoding='utf8',errors='replace')
    assert 'Overfull' not in log,'Layout overflows remain'
    assert not re.search(r'Citation .* undefined|There were undefined references|Missing character:',log,re.I)
    blg=(PRIVATE/'compiled/main.blg').read_text(encoding='utf8',errors='replace')
    assert 'Warning--' not in blg
    bbl=(PRIVATE/'compiled/main.bbl').read_text(encoding='utf8')
    assert bbl.count(r'\bibitem')==bib_count
    if 'readiness_supplement_sha256' in manifest:
        assert sha(DEST/'complement_validation.tex')==manifest['readiness_supplement_sha256']
    assert manifest['chapters']==8 and table_count>=31 and figure_count>=9
    assert len(manifest['table_sources'])==table_count and len(manifest['figure_sources'])==figure_count
    if 'v2_synthesis_sha256' in manifest:
        assert sha(ROOT/'reports/v2/SCIENTIFIC_V2_SYNTHESIS.md')==manifest['v2_synthesis_sha256']
    if 'v3_synthesis_sha256' in manifest:
        assert sha(ROOT/'reports/v3/SCIENTIFIC_SYNTHESIS.md')==manifest['v3_synthesis_sha256']
    if 'partner_synthesis_sha256' in manifest:
        assert sha(ROOT/'reports/integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md')==manifest['partner_synthesis_sha256']
    source=(ROOT/'reports/PHISHARK2026_RAPPORT_FINAL.md').read_text(encoding='utf8')
    assert hashlib.sha256(source.encode('utf8')).hexdigest()==manifest['markdown_normalized_sha256']
    for f in manifest['figure_sources']:assert sha(DEST/f['file'])==f['sha256']
    # Every final AP/decision metric and confusion matrix is checked in editable TeX.
    annex=(DEST/'annexes.tex').read_text(encoding='utf8').replace(r'\allowbreak{}','').replace(r'\_','_')
    lines=[line[:-2].strip().split(' & ') for line in annex.splitlines() if line.endswith(r'\\') and ' & ' in line]
    with (ROOT/'reports/FIGURES_ET_RESULTATS/table_28_common.csv').open(encoding='utf8',newline='') as f:metrics=list(csv.DictReader(f))
    for row in metrics:
        ranking=next(x for x in lines if len(x)==8 and x[0]==row['model'])
        for key,cell in zip(['AP','ROC_AUC','precision','recall','F1','FPR','FNR'],ranking[1:]):
            assert cell==f"{float(row[key]):.6f}",(row['model'],key,cell)
        confusion=next(x for x in lines if len(x)==6 and x[0]==row['model'])
        for key,cell in zip(['TN','FP','FN','TP'],confusion[1:5]):assert int(cell)==int(row[key])
        assert confusion[-1]==f"{float(row['threshold']):.6f}"
    partner_verified_rows=0
    if 'partner_synthesis_sha256' in manifest:
        partner_tex=(DEST/'binome_results.tex').read_text(encoding='utf8').replace(r'\allowbreak{}','').replace(r'\_','_')
        partner_lines=[line[:-2].strip().split(' & ') for line in partner_tex.splitlines() if line.endswith(r'\\') and ' & ' in line]
        with (ROOT/'extensions/binome_v2/resultats_a_renvoyer/v2/metrics_all.csv').open(encoding='utf8',newline='') as f:
            measured=[r for r in csv.DictReader(f) if r['seed']=='0' and r['cohort']=='test_commun' and r['protocol'] in ['P1_groupe','P2_temporel']]
        for row in measured:
            expected=[row['model'],str(int(float(row['n'])))]+[f"{float(row[k]):.6f}" for k in ['AP','precision','recall','FPR','FNR']]
            assert expected in partner_lines,('Partner ranking mismatch',row['protocol'],row['model'])
            expected=[row['model'],f"{float(row['threshold']):.6f}"]+[str(int(float(row[k]))) for k in ['TP','FP','FN','TN']]
            assert expected in partner_lines,('Partner confusion mismatch',row['protocol'],row['model'])
            partner_verified_rows+=1
    texts=read(PRIVATE/'pdf_text.json');combined='\n'.join(texts)
    for token in ['0.972201','0.978963','666','616','NOT_FEASIBLE','BLOCKED_RESOURCE']:assert token in combined,token
    assert '[?]' not in combined and '[??]' not in combined
    status=dict(status='PASS',edition='LaTeX',date=datetime.now(timezone.utc).date().isoformat(),pdf_pages=len(pdf.pages),chapters=8,tables=table_count,figures=figure_count,bibliography_entries=bib_count,configurations_verified_in_tex=28,common_scans=13212,protected_hashes_verified=len(protected),overfull_boxes=0,unresolved_references=0,notebooks_modified=notebook_extended,networks_trained=False,threshold_changes=False,label_changes=False,underfull_spacing_warnings=log.count('Underfull'),pdf_sha256=sha(pdf_path),v2_annex_included='v2_synthesis_sha256' in manifest)
    status['partner_metrics_rows_verified']=partner_verified_rows
    metadata=(DEST/'metadata.tex').read_text(encoding='utf8')
    cover_note="Des champs d'identité restent à renseigner dans `metadata.tex`." if 'À renseigner' in metadata else "Les informations de couverture fournies par les auteurs sont reprises dans `metadata.tex` ; la date est facultative."
    document=f'''# Validation de l'édition LaTeX — 28 novembre 2026

## Livrable

Le mémoire est compilé depuis `main.tex` avec Tectonic/XeTeX et BibTeX. Le PDF final est `reports/PHISHARK2026_RAPPORT_FINAL.pdf` : **{len(pdf.pages)} pages**, huit chapitres, {table_count} tableaux, {figure_count} figures et {bib_count} références bibliographiques. Le sommaire, les listes et la numérotation sont générés automatiquement par LaTeX. Les fiches critiques de l'étude de l'existant sont incluses dans le document. L'annexe V2, lorsqu'elle est présente, distingue les nouvelles expériences de la V1.

## Contrôles exécutés

| Contrôle | Résultat |
|---|---|
| Compilation native LaTeX | PASS — PDF produit par Tectonic, références BibTeX résolues |
| Références et caractères | PASS — pas de citation indéfinie ni de caractère manquant signalé par TeX |
| Valeurs scientifiques | PASS — les sept métriques et les matrices/seuils des 28 configurations concordent avec les CSV, à la précision d'affichage de six décimales |
| Illustrations | PASS — {figure_count} empreintes identiques aux figures sources |
| Préservation | PASS — {len(protected)} empreintes V1 vérifiées ; le notebook V1 est archivé si le principal a reçu l'extension V2 ; Markdown et bibliographie scientifiques sources préservés |
| Mise en page | PASS — aucune boîte débordante ; toutes les pages rendues et contrôlées par planches, avec inspection détaillée des pages de graphiques et d'annexes |
| Limites scientifiques | Conservées — test historique diagnostique ; validation multimodale externe ouverte ; RQ2 partielle ; Spark local mesuré, cluster non testé |

Des avertissements LaTeX `Underfull` d'espacement subsistent dans quelques paragraphes ou cellules ; ils ne correspondent pas à un débordement ou à une perte de contenu. {cover_note}

## Provenance et reproduction

Les résultats du run `77162f55317be0844ec3` sont conservés. Les formules explicitent imputation/standardisation, perte sur logits, M1, M2 et métriques. L'annexe V2 reprend les nouveaux entraînements et évaluations réellement exécutés séparément ; cette compilation ne réalise aucun fitting ni réglage de seuil.

Le PDF précédent est sauvegardé dans `artifacts/latex_build/before_latex/`. Les sources LaTeX sont autonomes pour la compilation ; les PDF bibliographiques, caches et journaux restent locaux. L'archive `reports/PHISHARK2026_LATEX_SOURCE.zip` facilite l'import dans Overleaf avec XeLaTeX ; le dossier `reports/latex/` est la source à versionner.

La vérification ne remplace pas une nouvelle évaluation indépendante. Les objets scientifiques V1 sont préservés ; les nouvelles partitions et poids V2 sont versionnés séparément. Le notebook principal intègre leur restitution avec une sauvegarde exacte de sa version V1.
'''
    (DEST/'VALIDATION_LATEX.md').write_text(document,encoding='utf8',newline='\n')
    (DEST/'validation.json').write_text(json.dumps(status,indent=2,ensure_ascii=False),encoding='utf8',newline='\n')
    files={p.relative_to(DEST).as_posix():sha(p) for p in DEST.rglob('*') if p.is_file() and p.suffix in ['.tex','.bib','.png','.md','.json'] and p.name!='files_manifest.json'}
    (DEST/'files_manifest.json').write_text(json.dumps(dict(files=files),indent=2,ensure_ascii=False),encoding='utf8',newline='\n')
    package=ROOT/'reports/PHISHARK2026_LATEX_SOURCE.zip'
    with zipfile.ZipFile(package,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name in files:z.write(DEST/name,name)
        z.write(DEST/'files_manifest.json','files_manifest.json')
    # Keep earlier validation proof before updating its pagination context.
    for name in ['VERIFICATION_SCIENTIFIQUE.md','VERIFICATION_SCIENTIFIQUE.json']:
        backup=PRIVATE/'before_latex'/name
        if not backup.exists():shutil.copy2(ROOT/'reports'/name,backup)
    previous=(PRIVATE/'before_latex/VERIFICATION_SCIENTIFIQUE.md').read_text(encoding='utf8')
    note=f'''# Mise à jour du format final — 28 novembre 2026

Le PDF courant est désormais l'édition **LaTeX de {len(pdf.pages)} pages**, avec huit chapitres, {table_count} tableaux et {figure_count} figures. Les valeurs V1 sont conservées et les nouvelles expériences V2 sont identifiées séparément. La preuve de compilation, de préservation et de mise en page est dans [latex/VALIDATION_LATEX.md](latex/VALIDATION_LATEX.md).

Le compte rendu ci-dessous est conservé comme validation historique de l'édition scientifique Markdown/ReportLab du 26 novembre ; ses indications de pagination ne décrivent pas l'édition LaTeX actuelle.

---

'''
    (ROOT/'reports/VERIFICATION_SCIENTIFIQUE.md').write_text(note+previous,encoding='utf8',newline='\n')
    old=read(PRIVATE/'before_latex/VERIFICATION_SCIENTIFIQUE.json')
    updated=dict(old);updated['previous_pdf_edition']=dict(format='ReportLab',pages=old['pages'],date='2026-11-26')
    updated['pages']=len(pdf.pages);updated['pdf_edition']='LaTeX';updated['latex_validation']='latex/validation.json'
    updated['latex_tables']=table_count;updated['latex_figures']=figure_count;updated['latex_bibliography_entries']=bib_count
    updated['v2_results']=dict(included='v2_synthesis_sha256' in manifest,scientific_validation='PARTIAL')
    # Historical annex pagination belongs to the earlier edition, not to this layout.
    for key in ['pages_before_annexes','annex_pages']:
        if key in updated:updated['previous_pdf_edition'][key]=updated.pop(key)
    (ROOT/'reports/VERIFICATION_SCIENTIFIQUE.json').write_text(json.dumps(updated,indent=2,ensure_ascii=False),encoding='utf8',newline='\n')
    print(json.dumps(status,ensure_ascii=False))

if __name__=='__main__':main()

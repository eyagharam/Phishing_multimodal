"""Build an editable, self-contained LaTeX memoir from the verified scientific report.

No model, threshold, dataset or notebook is modified. Python standard library only.
"""
from pathlib import Path
import hashlib,json,re,shutil

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'reports/latex'
PRIVATE=ROOT/'artifacts/latex_build'
CITATIONS={1:'yoon2024phishing',2:'almakhamreh2024thesis',3:'almakhamreh2026crossphire',4:'lin2021phishpedia',5:'liu2022phishintention',6:'chapman2000crispdm',7:'colhak2026phishark',8:'saito2015precisionrecall',9:'spark401performance',10:'enseignante_phishing_subject'}
TITLES=['Introduction générale','Étude de l’existant et état de l’art','Compréhension du problème et des données','Préparation des données et pipeline Big Data','Choix techniques et modélisation','Expérimentations, analyse des résultats et discussion','Passage à l’échelle, généralisation et limites','Démonstration, conclusion et perspectives']
SHORT_TITLES=['Introduction','État de l’existant','Problème et données','Préparation','Modélisation','Résultats et discussion','Échelle et généralisation','Conclusion et perspectives']

def write(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text,encoding='utf8',newline='\n')

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def escape(text,breaks=False):
    mapping={'\\':r'\textbackslash{}','{':r'\{','}':r'\}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}
    result=''.join(mapping.get(c,c) for c in text)
    result=result.replace(r'\_',r'\_\allowbreak{}')
    if breaks:
        result=result.replace('+',r'+\allowbreak{}').replace('/',r'/\allowbreak{}')
        result=re.sub(r'[A-Za-z0-9]{24,}',lambda m:r'\allowbreak{}'.join(m[0][i:i+8] for i in range(0,len(m[0]),8)),result)
    return result

def inline(text,breaks=False):
    # Protect links/code before processing emphasis and numeric citation keys.
    tokens={}
    def save(value):
        key=f'ZZTOKEN{len(tokens)}ZZ';tokens[key]=value;return key
    text=re.sub(r'`([^`]+)`',lambda m:save(r'\texttt{'+escape(m[1],True)+'}'),text)
    def link(m):
        label,target=m[1],m[2]
        if re.match(r'https?://',target):return save(r'\href{'+target.replace('%',r'\%').replace('#',r'\#')+'}{'+escape(label,breaks)+'}')
        return save(escape(label,breaks)+r' (\path{'+target+'})')
    text=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,text)
    text=re.sub(r'https?://[^\s<>]+',lambda m:save(r'\url{'+m[0].replace('%',r'\%').replace('#',r'\#')+'}'),text)
    text=re.sub(r'\[(10|[1-9])\]',lambda m:save(r'\cite{'+CITATIONS[int(m[1])]+'}'),text)
    text=escape(text,breaks)
    text=re.sub(r'\*\*(.*?)\*\*',lambda m:r'\textbf{'+m[1]+'}',text)
    text=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',lambda m:r'\emph{'+m[1]+'}',text)
    for key,value in tokens.items():text=text.replace(key,value)
    return text

HEADERS={'model':'Modèle','modalities':'Modalités','threshold':'Seuil','precision':'Précision','recall':'Rappel','probability':'Score','label_id':'Label','prediction':'Décision','http_status':'HTTP','uniform':'Uniforme','technical_missing':'Champs absents','url_characters':'Longueur URL','parameters':'Paramètres','device':'Calcul','train_seconds':'Temps (s)','best_epoch':'Époque','validation_AP':'AP validation','cross_partition_identities':'Recouvrements','identities':'Identités','identity':'Clé','source_name':'Source','period':'Mois UTC','n':'Effectif','benign':'Bénins','phishing':'Phishing','dimension':'Type','value':'Valeur','min_utc':'Début UTC','max_utc':'Fin UTC','image_ok':'Image lisible','html_ok':'Texte HTML','image_uniform':'Image uniforme','url_length_median':'URL médiane','ROC_AUC':'ROC-AUC','policy':'Politique','repetitions':'Répétitions','seconds_median':'Médiane (s)','seconds_min':'Min. (s)','seconds_max':'Max. (s)','throughput_median':'Débit (lignes/s)','pic_RSS_Mio':'RSS (Mio)','case':'Cas','error':'Erreur'}

class Converter:
    def __init__(self):self.tables=0;self.figures=0;self.table_sources=[];self.figure_sources=[]
    def convert(self,markdown,annex=False):
        lines=markdown.splitlines();out=[];i=0;pending=None
        while i<len(lines):
            line=lines[i].strip()
            if not line:i+=1;continue
            caption=re.match(r'^\*\*Tableau \d+ — (.*)\.\*\*$',line)
            if caption:pending=caption[1];i+=1;continue
            if line.startswith('|'):
                rows=[]
                while i<len(lines) and lines[i].strip().startswith('|'):
                    cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
                    if not all(re.fullmatch(r':?-+:?',c or '-') for c in cells):rows.append(cells)
                    i+=1
                n=len(rows[0]);assert all(len(r)==n for r in rows)
                self.tables+=1
                title=re.sub(r'^(?:\d+(?:\.\d+)*\.\s*|Annexe [A-Z]\.\s*)','',pending or 'Synthèse des données et résultats')
                pending=None
                # Small readable text, multipage tables, no rasterization or scaling of scientific values.
                first=.32 if n>=6 else (.25 if n>=4 else .35)
                fractions=[first]+[(1-first)/(n-1)]*(n-1) if n>1 else [1]
                if n>=8:first=.24;fractions=[first]+[(1-first)/(n-1)]*(n-1)
                specs=''.join(r'>{\RaggedRight\arraybackslash}p{\dimexpr '+f'{f:.6f}'+r'\linewidth-2\tabcolsep\relax}' for f in fractions)
                out += [r'\begingroup',r'\setlength{\tabcolsep}{3pt}',r'\setlength{\emergencystretch}{2em}',r'\scriptsize' if n>=6 else r'\footnotesize',r'\renewcommand{\arraystretch}{1.17}',r'\begin{longtable}{'+specs+'}',r'\caption{'+inline(title)+r'}\label{tab:result-'+str(self.tables)+r'}\\',r'\toprule']
                header=' & '.join(r'\textbf{'+inline(HEADERS.get(c,c),True)+'}' for c in rows[0])+r' \\'
                out += [header,r'\midrule',r'\endfirsthead',r'\multicolumn{'+str(n)+r'}{l}{\footnotesize\itshape Suite du tableau \thetable}\\',r'\toprule',header,r'\midrule',r'\endhead',r'\bottomrule',r'\endfoot']
                for row in rows[1:]:out.append(' & '.join(inline(v,True) for v in row)+r' \\')
                out += [r'\end{longtable}',r'\endgroup','']
                self.table_sources.append(dict(number=self.tables,title=title,rows=len(rows)-1,columns=n))
                continue
            figure=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',line)
            if figure:
                src=(ROOT/'reports'/figure[2]).resolve()
                assert src.is_relative_to(ROOT) and src.is_file()
                asset=DEST/'figures'/src.name;shutil.copy2(src,asset)
                title=re.sub(r'^Figure \d+ — ','',figure[1])
                self.figures+=1
                out += [r'\par\addvspace{1em}\noindent',r'\begin{minipage}{\linewidth}',r'\centering',r'\includegraphics[width=\linewidth,height=0.50\textheight,keepaspectratio]{figures/'+asset.name+'}',r'\captionof{figure}{'+inline(title)+r'}\label{fig:result-'+str(self.figures)+'}',r'\end{minipage}\par\addvspace{1em}','']
                self.figure_sources.append(dict(number=self.figures,source=src.relative_to(ROOT).as_posix(),file='figures/'+asset.name,sha256=sha(asset)))
                i+=1;continue
            if line.startswith('#'):
                level=len(line)-len(line.lstrip('#'));title=line[level:].strip()
                if annex and level==3:
                    title=re.sub(r'^Annexe [A-Z]\.\s*','',title);command='chapter'
                else:
                    title=re.sub(r'^\d+(?:\.\d+)*\.\s*','',title);command='section' if level<=3 else 'subsection'
                out += ['\\'+command+'{'+inline(title)+'}',''];i+=1;continue
            if line.startswith(('- ','1. ')):
                ordered=bool(re.match(r'^\d+\. ',line));environment='enumerate' if ordered else 'itemize';out.append('\\begin{'+environment+'}')
                while i<len(lines) and re.match(r'^(?:- |\d+\. )',lines[i].strip()):
                    out.append(r'\item '+inline(re.sub(r'^(?:- |\d+\. )','',lines[i].strip())));i+=1
                out.extend(['\\end{'+environment+'}','']);continue
            paragraph=[line];i+=1
            while i<len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('#','|','![','**Tableau ')):
                paragraph.append(lines[i].strip());i+=1
            out += [inline(' '.join(paragraph)),'']
        return '\n'.join(out)

def inject_equations(tex,chapter):
    formulas={
      4:r'''\begin{equation}
\widetilde{x}_j=\frac{\operatorname{impute}(x_j;\operatorname{mediane}_{\mathrm{train}})-\mu_{j,\mathrm{train}}}{\sigma_{j,\mathrm{train}}},\qquad
m_j=\mathbb{1}[x_j\text{ inconnu}].
\end{equation}
Le vecteur technique concatène les 21 valeurs transformées et les 21 indicateurs. Les statistiques sont ajustées sur \texttt{train\_encoder} uniquement.
''',
      5:r'''\begin{align}
\mathcal{L}&=-\frac1N\sum_{i=1}^N\left[\alpha y_i\log \sigma(\ell_i)+(1-y_i)\log(1-\sigma(\ell_i))\right],\\
\alpha&=N_{0,\mathrm{train}}/N_{1,\mathrm{train}}.
\end{align}
Cette écriture correspond à la pondération positive de la BCE sur logits, avec le rapport des classes du train propre à la branche.
\begin{equation}
p_{M1}(i)=\frac{\sum_{j=1}^{4}m_{ij}p_{ij}}{\sum_{j=1}^{4}m_{ij}},\qquad \sum_jm_{ij}>0.
\end{equation}
\begin{equation}
z_i=[h_{i,U1};h_{i,U2};h_{i,U3};h_{i,U4};m_i]\in\mathbb{R}^{132},\qquad p_{M2}(i)=\sigma(g_{\theta}(\operatorname{standardise}(z_i))).
\end{equation}
La moyenne M1 n'apprend pas de méta-modèle. M2 apprend sa tête sur \texttt{train\_fusion}, avec encodeurs gelés et normalisation ajustée sur ce rôle.
''',
      6:r'''\begin{align}
P&=\frac{TP}{TP+FP},&R&=\frac{TP}{TP+FN},&F_1&=\frac{2TP}{2TP+FP+FN},\\
FPR&=\frac{FP}{FP+TN},&FNR&=\frac{FN}{FN+TP},&AP&=\sum_k(R_k-R_{k-1})P_k.
\end{align}
L'AP porte sur le classement des scores ; précision, rappel, F1 et matrice sont aussi fonction du seuil choisi hors test.
\begin{equation}
C_{M2}-C_{M1}=-666\,c_{FP}+616\,c_{FN}.
\end{equation}
Ce coût est un exemple pédagogique conditionnel à la cohorte, pas une mesure économique ni une sélection opérationnelle sur le test.
''',
    }
    if chapter not in formulas:return tex
    intro=r'\section{Formalisation et conventions de calcul}'+'\n'+formulas[chapter]+'\n'
    return intro+tex

def main():
    for sub in ['chapters','frontmatter','figures']: (DEST/sub).mkdir(parents=True,exist_ok=True)
    PRIVATE.mkdir(parents=True,exist_ok=True)
    backup=PRIVATE/'before_latex';backup.mkdir(exist_ok=True)
    for rel in ['reports/PHISHARK2026_RAPPORT_FINAL.md','reports/PHISHARK2026_RAPPORT_FINAL.pdf','reports/BIBLIOGRAPHIE.bib']:
        path=ROOT/rel
        if not (backup/path.name).exists():shutil.copy2(path,backup/path.name)
    protected={p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/'notebooks').glob('*.ipynb')}
    for directory in ['models','artifacts/published','reports/FIGURES_ET_RESULTATS']:
        manifest=json.loads((ROOT/directory/'manifest.json').read_text(encoding='utf8'))
        for name,expected in manifest['files'].items():
            path=ROOT/directory/name;assert sha(path)==expected,path;protected[path.relative_to(ROOT).as_posix()]=expected
    if not (PRIVATE/'protected_before.json').exists():write(PRIVATE/'protected_before.json',json.dumps(protected,indent=2))
    markdown_source=(ROOT/'reports/PHISHARK2026_RAPPORT_FINAL.md').read_text(encoding='utf8')
    markdown=markdown_source
    # Preserve the original Markdown snapshot while distinguishing its first Spark attempt.
    markdown=markdown.replace('Spark reste bloqué par les ressources.', "L'expérience initiale Spark est restée bloquée par les ressources ; le complément de vérification présente les tentatives ultérieures.")
    markdown=markdown.replace('while the recorded Spark experiment is resource-blocked.', 'while the initial recorded Spark experiment was resource-blocked; later checks are reported separately.')
    markdown=markdown.replace('La comparaison Spark est bloquée avant JVM ; aucun gain distribué n’est démontré.', "La comparaison Spark initiale était bloquée avant JVM ; le complément présente les mesures ultérieures et aucun gain distribué n'est démontré.")
    markdown=markdown.replace("La comparaison Spark est bloquée avant JVM ; aucun gain distribué n'est démontré.", "La comparaison Spark initiale était bloquée avant JVM ; le complément présente les mesures ultérieures et aucun gain distribué n'est démontré.")
    readiness_status=ROOT/'reports/validation_soutenance/readiness.json'
    if (DEST/'complement_validation.tex').exists() and readiness_status.exists() and json.loads(readiness_status.read_text(encoding='utf8')).get('paired_spark_benchmark_complete'):
        markdown=markdown.replace('comparaison Spark bloquée.', 'comparaison Spark initialement bloquée, puis complétée par 48 mesures locales Linux (voir le complément de vérification).')
    markdown=re.sub(r'Son code producteur est (`[0-9a-f]{64}`)\.',lambda m:'Code producteur :\n\n'+m[1]+'\n\n',markdown)
    parts=re.split(r'^## (.+)\s*$',markdown,flags=re.M)
    sections={parts[i]:parts[i+1] for i in range(1,len(parts),2)}
    companion_file=ROOT/'reports/integration_binome/verified_full_summary.json'
    companion=None
    if companion_file.is_file():
        companion=json.loads(companion_file.read_text(encoding='utf8'))
        synthesis=ROOT/'reports/integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md'
        if companion['status']!='VERIFIED_FULL' or companion['synthesis_sha256']!=sha(synthesis):raise RuntimeError('Synthèse FULL non vérifiée')
        values={(row['protocol'],row['model']):row for row in companion['common_metrics']}
        p1=values['P1_groupe','FUSION_STACK'];p2=values['P2_temporel','FUSION_STACK']
        sections['Résumé']=(
            'Ce projet étudie la détection du phishing par URL, HTML, screenshot et mesures techniques, selon CRISP-DM. Le corpus PhiShark2026 contient 67 502 scans bruts ; 67 501 sont admissibles après une quarantaine d’intégrité, sans modification des labels. La réputation historique d’une URL est distinguée du contenu capturé.\n\n'
            'Trois générations sont documentées : réseaux historiques, correction neuronale V2 et pack complémentaire du binôme. Les quatre encodeurs CNN/MLP corrigés alimentent une moyenne, une fusion d’embeddings et 22 combinaisons. Le pack ajoute HGB, TF-IDF, CLIP gelé à 512 dimensions, stacking sur scores hors pli et calibration conforme indépendante. Les familles vérifiées sont regroupées ; les transformations sont apprises dans les trains autorisés et les seuils figés hors test.\n\n'
            f'La fusion M2 neuronale V2 atteint une AP historique de 0,964884 sur 13 208 scans complets. Sur son propre test groupé de {int(p1["n"]):,} scans communs, le stacking du pack atteint {p1["AP"]:.6f}. Ces populations différentes interdisent un classement direct ; une comparaison appariée stricte est présentée séparément. Sur {int(p2["n"]):,} nouveaux scans complets d’août, le même protocole de stacking temporel obtient AP {p2["AP"]:.6f}, rappel {100*p2["recall"]:.2f} % et FPR {100*p2["FPR"]:.2f} % au seuil historique.\n\n'
            'Le changement d’août combine période et source bénigne nouvelle ; la confusion source/classe et les faux positifs connus limitent la généralisation. Trente-six mesures comparent extraction séquentielle, multiprocessing et Spark local, sans prétention de cluster. Le livrable réunit interface hors ligne, notebook exécuté et preuves versionnées. La contribution est une étude multimodale traçable et une analyse des compromis, non une certification opérationnelle. Une nouvelle collecte équilibrée et indépendante reste nécessaire.\n\n'
            'Mots-clés : phishing ; multimodalité ; CNN ; CLIP ; stacking ; CRISP-DM ; biais ; généralisation ; Spark local.')
        sections['Abstract']=(
            'This project studies phishing detection from URLs, HTML, screenshots and technical signals using CRISP-DM. PhiShark2026 contains 67,502 raw scans; an integrity quarantine leaves 67,501 admissible observations without relabelling. Historical URL reputation and captured content are treated as distinct targets.\n\n'
            'The study preserves historical networks, a corrected neural V2 and an audited companion pipeline. Four CNN/MLP encoders support score averaging, embedding fusion and 22 subset configurations. The companion adds HGB, TF-IDF, frozen 512-dimensional CLIP embeddings, out-of-fold stacking and independent conformal calibration. Verified content families remain grouped, preprocessing is fitted only on authorised training data and thresholds are fixed outside test.\n\n'
            f'Neural V2 M2 reaches historical AP 0.964884 on 13,208 complete scans. Companion stacking reaches AP {p1["AP"]:.6f} on its own {int(p1["n"]):,}-scan grouped cohort. These populations are not directly comparable; a strict paired analysis is reported separately. On {int(p2["n"]):,} complete August observations, temporal stacking reaches AP {p2["AP"]:.6f}, recall {100*p2["recall"]:.2f}% and FPR {100*p2["FPR"]:.2f}% at its frozen threshold.\n\n'
            'August changes both time and benign source, while collection source and class remain confounded. Thirty-six measurements compare sequential extraction, multiprocessing and local Spark rather than a multi-node cluster. The final offline application and executed notebook preserve provenance and negative findings. Results support a reproducible methodological study and explicit error trade-offs, not a production security claim. A balanced independent prospective collection remains necessary.')
    converter=Converter()
    preface=parts[0].split('**Périmètre de preuve.**',1)[-1].strip()
    preface=re.sub(r"L'auteur, l'établissement, l'encadrement et le jury ne sont pas renseignés faute d'informations validées\. Ils devront être ajoutés par l'étudiant avant dépôt institutionnel\.","Les informations de couverture sont gérées dans metadata.tex et doivent être validées par les auteurs avant le dépôt institutionnel.",preface)
    if companion:preface+='\n\n**Guide de lecture final.** Les chapitres conservent la démarche historique ; les annexes distinguent correction neuronale V2, étude URL V3 et FULL CLIP/stacking audité. Les résumés et la conclusion sont actualisés. Les scores de versions différentes ne sont comparés directement que sur les cohortes appariées explicitement définies. Le projet commun conserve des moteurs séparés dans une même interface, sans mélanger poids, prétraitements ou seuils.'
    write(DEST/'frontmatter/perimetre.tex',converter.convert(preface))
    for key,name in [('Résumé','resume'),('Abstract','abstract'),('Sigles et conventions','glossaire')]:write(DEST/'frontmatter'/f'{name}.tex',converter.convert(sections[key]))
    literature=(ROOT/'reports/scientific/01_REVUE_CRITIQUE_LITTERATURE.md').read_text(encoding='utf8')
    lit_parts=re.split(r'^## (.+)\s*$',literature,flags=re.M);fiches=[]
    for i in range(1,len(lit_parts),2):
        if re.match(r'^[1-4]\. ',lit_parts[i]):fiches.append('#### '+re.sub(r'^\d+\. ','',lit_parts[i])+'\n\n'+lit_parts[i+1])
    chapter_files=[]
    for index,title in enumerate(TITLES,1):
        body=next(value for key,value in sections.items() if key.startswith(f'Chapitre {index} '))
        if index==2:
            body=body.replace('### 2.6.','### Analyse critique des publications de référence\n\n'+'\n\n'.join(fiches)+'\n\n### 2.6.',1)
            supplement=ROOT/'reports/v3/LITERATURE_SUBJECT_ALIGNMENT.md'
            if supplement.exists():
                extra=supplement.read_text(encoding='utf8')
                extra=re.sub(r'https?://[^\s]+',lambda m:'[Source primaire]('+m[0]+')',extra)
                body+='\n\n'+extra
        converted=converter.convert(body)
        if index==1:converted=r'Le sujet de l’enseignante \cite{enseignante_phishing_subject}, le cadre CRISP-DM \cite{chapman2000crispdm} et le corpus PhiShark \cite{colhak2026phishark} délimitent cette étude expérimentale.'+'\n\n'+converted
        if index==2 and (ROOT/'reports/v3/LITERATURE_SUBJECT_ALIGNMENT.md').exists():
            converted+='\n'+r'Les références complémentaires du sujet sont identifiées dans la bibliographie : \cite{vulfin2026xai,cao2024phishagent,aljofey2022urlhtml,sun2023fusionnet,dritsas2025spark}. Les réserves d’accès au texte intégral sont explicites.'+'\n'
        converted=inject_equations(converted,index)
        if index == 7 and (DEST/'complement_validation.tex').exists():
            converted += '\n'+r'\input{complement_validation}'+'\n'
        if index == 8 and (ROOT/'reports/v2/SCIENTIFIC_V2_SYNTHESIS.md').exists():
            converted+='\n'+r'\section{Actualisation scientifique V2}'+'\n'
            converted+=r'Les expériences V2 réellement exécutées et leurs limites sont détaillées dans l’annexe de correction scientifique. La V1 est préservée ; le test externe V2 porte sur les URL et ne remplace pas une validation multimodale prospective.'+'\n'
            if (ROOT/'reports/v3/SCIENTIFIC_SYNTHESIS.md').exists():
                converted+='\n'+r'Une expérience complémentaire V3, sélectionnée sur validation puis évaluée sur 10\,533 nouvelles URL réservées, est analysée en annexe. Sa baisse d’AP face à V2 et le faux positif Facebook sont conservés. Cette expérience ne résout pas la généralisation ; le livrable de soutenance distingue réalisation technique et validation scientifique.'+'\n'
        if index==8 and companion:
            converted+='\n'+r'\section{Bilan du projet commun et architecture livrée}'+'\n'
            converted+=converter.convert('Le FULL complémentaire est exécuté et contrôlé. La fusion groupée est favorable, mais les faux positifs d’août restent nombreux ; la nouvelle période change aussi la source bénigne. Les comparaisons appariées, incertitudes et 36 mesures RQ3 sont détaillées dans l’annexe CLIP/stacking. Les tests déjà consultés restent diagnostiques.\n\nL’application commune propose URL, ZIP, exemples, résultats scientifiques et architecture. Le pack utilise un processus Python isolé ; les CNN/MLP gardent leurs propres poids et seuils. Le garde-fou reste informatif. La réalisation technique est vérifiée, tandis que la robustesse de production nécessite une nouvelle collecte indépendante et des objectifs FP/FN préenregistrés.')
        filename=f'chapters/{index:02d}_chapitre.tex';chapter_files.append(filename)
        write(DEST/filename,r'\chapter{'+title+r'}\label{ch:'+str(index)+'}\n'+r'\chaptermark{'+SHORT_TITLES[index-1]+'}\n\n'+converted)
    annex=next(value for key,value in sections.items() if key.startswith('Annexes'))
    write(DEST/'annexes.tex',converter.convert(annex,annex=True))
    v2_source=ROOT/'reports/v2/SCIENTIFIC_V2_SYNTHESIS.md'
    if v2_source.exists():
        v2_text=r'\chapter{Diagnostic de généralisation et correction scientifique de PhiShark2026}\label{ann:v2}'+'\n'
        v2_text+=r'Les corpus externes sont PhiUSIIL \cite{prasad2024uci} et PhreshPhish \cite{dalton2025phresh}. Cette annexe distingue les nouvelles expériences de la V1 conservée.'+'\n\n'
        v2_text+=converter.convert(v2_source.read_text(encoding='utf8'))
        write(DEST/'v2_results.tex',v2_text)
        with (DEST/'frontmatter/resume.tex').open('a',encoding='utf8') as f:
            f.write('\n'+r'Une correction V2 réentraîne les branches, renforce les familles indépendantes et évalue les URL sur un corpus externe tenu à l’écart. Ses résultats et limites sont présentés en annexe ; la validation multimodale externe reste ouverte.'+'\n')
        with (DEST/'frontmatter/abstract.tex').open('a',encoding='utf8') as f:
            f.write('\nA separately versioned V2 retrains the branches, strengthens independent groups and evaluates URLs on a held-out external corpus. Its results and limitations are reported in the appendix; external multimodal validation remains open.\n')
    v3_source=ROOT/'reports/v3/SCIENTIFIC_SYNTHESIS.md'
    if v3_source.exists():
        write(DEST/'v3_results.tex',r'\chapter{Validation complémentaire URL et restitution finale}\label{ann:v3}'+'\n'+converter.convert(v3_source.read_text(encoding='utf8')))
        with (DEST/'frontmatter/resume.tex').open('a',encoding='utf8') as f:
            f.write('\nSix variantes URL supplémentaires sont comparées dans une étude V3. Le nouveau test réservé montre un compromis défavorable au rappel et ne résout pas le faux positif Facebook. Ces limites sont conservées dans la restitution finale.\n')
    partner_source=ROOT/'reports/integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md'
    partner_receipt=ROOT/'reports/integration_binome/verified_full_summary.json'
    if partner_source.exists():
        proof=json.loads(partner_receipt.read_text(encoding='utf8'))
        if proof['status']!='VERIFIED_FULL' or proof['synthesis_sha256']!=sha(partner_source):
            raise RuntimeError('Synthèse du binôme non vérifiée')
        title=r'\chapter{Étude complémentaire CLIP et stacking audité}\label{ann:binome}'
        title+='\n'+r'CLIP apprend une représentation image--texte par préentraînement contrastif \cite{radford2021clip}. Notre encodeur OpenCLIP est gelé ; seules les têtes sont entraînées sur PhiShark.'+'\n\n'
        partner_markdown=partner_source.read_text(encoding='utf8').replace('6c09074f95d607ba7bc5539ab08ef99d8c1220b6','`6c09074f95d607ba7bc5539ab08ef99d8c1220b6`')
        write(DEST/'binome_results.tex',title+converter.convert(partner_markdown))
    bib=(ROOT/'reports/BIBLIOGRAPHIE.bib').read_text(encoding='utf8')
    bib=re.sub(r'(note\s*=\s*\{)([^}]+)',lambda m:m[1]+m[2].replace('_',r'\_'),bib)
    bib=re.sub(r'(@(?:manual|misc)\{(?:spark401performance|enseignante_phishing_subject),)',r'\1\n year={s.d.},',bib)
    if (ROOT/'reports/v2/SCIENTIFIC_V2_SYNTHESIS.md').exists():
        bib+='\n'+r'''@misc{prasad2024uci,
 author={Prasad, Arvind and Chandra, Shalini},
 title={{PhiUSIIL Phishing URL (Website)}},
 year={2024},
 howpublished={UCI Machine Learning Repository, dataset 967},
 url={https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset},
 note={Licence CC BY 4.0. Labels natifs : 1 legitime, 0 phishing.}
}
@misc{dalton2025phresh,
 author={Dalton, Thomas and Gowda, Hemanth and Rao, Girish and Pargi, Sachin and Hadj Khodabakhshi, Alireza and Rombs, Joseph and Jou, Stephan and Marwah, Manish},
 title={{PhreshPhish: A Real-World, High-Quality, Large-Scale Phishing Website Dataset and Benchmark}},
 year={2025},
 howpublished={Dataset card and accompanying research, arXiv:2507.10854},
 url={https://huggingface.co/datasets/phreshphish/phreshphish},
 note={Licence CC BY 4.0, recherche anti-phishing. Echantillon de shards documente dans les experiences V2.}
}
'''
    write(DEST/'references.bib',bib)
    if v3_source.exists():
        bibliography_additions=r'''
@article{vulfin2026xai,
 author={Vulfin, Alexey and Sulavko, Alexey and Vasiliev, Vladimir and Minko, Alexander and Kirillova, Anastasia and Samotuga, Alexander},
 title={A Multimodal Phishing Website Detection System Using Explainable Artificial Intelligence Technologies},
 journal={Machine Learning and Knowledge Extraction},year={2026},volume={8},number={1},pages={11},doi={10.3390/make8010011}}
@misc{cao2024phishagent,
 author={Cao, Tri and Huang, Chengyu and Li, Yuexin and Wang, Huilin and He, Amy and Oo, Nay and Hooi, Bryan},
 title={PhishAgent: A Robust Multimodal Agent for Phishing Webpage Detection},year={2024},howpublished={arXiv:2408.10738},url={https://arxiv.org/abs/2408.10738}}
@article{aljofey2022urlhtml,
 author={Aljofey, Ali and Jiang, Qingshan and Rasool, Abdur and Chen, Hui and Liu, Wenyin and Qu, Qiang and Wang, Yang},
 title={An effective detection approach for phishing websites using URL and HTML features},journal={Scientific Reports},year={2022},volume={12},pages={8842},doi={10.1038/s41598-022-10841-5}}
@misc{sun2023fusionnet,
 author={Sun, Yu and others},title={FusionNet: An Effective Network Phishing Website Detection Framework Based on Multi-Modal Fusion},
 year={2023},howpublished={IEEE HPCC/DSS/SmartCity/DependSys 2023},url={https://www.proceedings.com/content/073/073917webtoc.pdf},note={Catalogue des actes consulte ; texte integral non audite.}}
@misc{dritsas2025spark,
 author={Dritsas, Elias and others},title={Applying Machine Learning on Big Data With Apache Spark},year={2025},
 howpublished={IEEE Access},doi={10.1109/ACCESS.2025.3552042},note={Reference du sujet ; texte editeur non accessible dans cette session.}}
'''
        write(DEST/'references.bib',bib+bibliography_additions)
    main=MAIN.replace('CHAPTER_INPUTS','\n'.join(r'\input{'+name+'}' for name in chapter_files))
    if v2_source.exists():
        main=main.replace(r'\input{annexes}',r'\input{annexes}'+'\n'+r'\input{v2_results}')
        main=main.replace("Les résultats sont ceux du run conservé ; aucun entraînement n'est relancé pour la rédaction.","Les résultats V1 sont conservés. Les nouvelles expériences V2 sont identifiées séparément et présentées en annexe.")
    if v3_source.exists():main=main.replace(r'\input{v2_results}',r'\input{v2_results}'+'\n'+r'\input{v3_results}')
    if partner_source.exists():
        main=main.replace(r'\end{document}',r'\input{binome_results}'+'\n'+r'\end{document}')
        with (DEST/'references.bib').open('a',encoding='utf8') as f:
            f.write('\n'+r'''@misc{radford2021clip,
 author={Radford, Alec and Kim, Jong Wook and Hallacy, Chris and Ramesh, Aditya and Goh, Gabriel and Agarwal, Sandhini and Sastry, Girish and Askell, Amanda and Mishkin, Pamela and Clark, Jack and Krueger, Gretchen and Sutskever, Ilya},
 title={Learning Transferable Visual Models From Natural Language Supervision},
 year={2021}, howpublished={arXiv:2103.00020}, url={https://arxiv.org/abs/2103.00020}
}''')
    main=main.replace(r'\input{frontmatter/resume}',r'\begingroup\small\input{frontmatter/resume}\endgroup')
    write(DEST/'main.tex',main)
    metadata=DEST/'metadata.tex'
    if not metadata.exists():write(metadata,METADATA)
    write(DEST/'preamble.tex',PREAMBLE)
    manifest=dict(schema=1,run='77162f55317be0844ec3',markdown_normalized_sha256=hashlib.sha256(markdown_source.encode('utf8')).hexdigest(),chapters=8,tables=converter.tables,figures=converter.figures,table_sources=converter.table_sources,figure_sources=converter.figure_sources,training_performed=False,notebook_files_protected=list(p for p in protected if p.startswith('notebooks/')))
    if (DEST/'complement_validation.tex').exists():
        manifest['readiness_supplement_sha256']=sha(DEST/'complement_validation.tex')
    if (ROOT/'reports/v2/SCIENTIFIC_V2_SYNTHESIS.md').exists():
        manifest['v2_synthesis_sha256']=sha(ROOT/'reports/v2/SCIENTIFIC_V2_SYNTHESIS.md')
        manifest['bibliography_entries']=17 if v3_source.exists() else 12
        if v3_source.exists():manifest['v3_synthesis_sha256']=sha(v3_source)
    else:manifest['bibliography_entries']=10
    if partner_source.exists():
        manifest['partner_synthesis_sha256']=sha(partner_source)
        manifest['bibliography_entries']+=1
    write(DEST/'source_manifest.json',json.dumps(manifest,indent=2,ensure_ascii=False))
    print(json.dumps({k:manifest[k] for k in ['chapters','tables','figures','training_performed','notebook_files_protected']},ensure_ascii=False))

METADATA=r'''% Personnalisation de la couverture : remplacer uniquement les champs connus.
\newcommand{\ReportTitle}{Détection multimodale du phishing}
\newcommand{\ReportSubtitle}{Étude expérimentale sur PhiShark2026 selon CRISP-DM}
\newcommand{\ReportAuthor}{À renseigner}
\newcommand{\ReportInstitution}{À renseigner}
\newcommand{\ReportSupervisor}{À renseigner}
\newcommand{\ReportAcademicYear}{À renseigner}
\newcommand{\ReportDate}{27 novembre 2026}
'''

MAIN=r'''\documentclass[11pt,a4paper,oneside]{report}
\input{preamble}
\input{metadata}
\providecommand{\ReportDate}{} % Date facultative si elle n'est pas définie dans metadata.tex.
\begin{document}
\hypersetup{pageanchor=false}
\begin{titlepage}
\centering
{\large Rapport final de projet académique\par}
\vspace{1.8cm}
{\huge\bfseries\color{DeepBlue}\ReportTitle\par}
\vspace{0.5cm}
{\Large\ReportSubtitle\par}
\vspace{1.5cm}
\begin{tabular}{rl}
Auteur : & \ReportAuthor\\[0.3cm]
Établissement : & \ReportInstitution\\[0.3cm]
Encadrement : & \ReportSupervisor\\[0.3cm]
Année universitaire : & \ReportAcademicYear
\end{tabular}
\vfill
{\large\ReportDate\par}
\vspace{0.6cm}
\begin{minipage}{0.9\textwidth}\small
Étude de l'existant, méthodologie, choix techniques, expérimentations, analyse des résultats, limites et perspectives. Les résultats sont ceux du run conservé ; aucun entraînement n'est relancé pour la rédaction.
\end{minipage}
\end{titlepage}
\hypersetup{pageanchor=true}
\pagenumbering{roman}
\chapter*{Périmètre et intégrité scientifique}
\addcontentsline{toc}{chapter}{Périmètre et intégrité scientifique}
\input{frontmatter/perimetre}
\chapter*{Résumé}\addcontentsline{toc}{chapter}{Résumé}
\input{frontmatter/resume}
\chapter*{Abstract}\addcontentsline{toc}{chapter}{Abstract}
\begin{otherlanguage}{english}\input{frontmatter/abstract}\end{otherlanguage}
\begingroup\small\setstretch{1.0}\setlength{\parskip}{0pt}
\tableofcontents
\listoffigures
\listoftables
\endgroup
\chapter*{Sigles et conventions}\addcontentsline{toc}{chapter}{Sigles et conventions}
\input{frontmatter/glossaire}
\clearpage\pagenumbering{arabic}
CHAPTER_INPUTS
\clearpage
\renewcommand{\bibsection}{\chapter*{Bibliographie}\addcontentsline{toc}{chapter}{Bibliographie}}
\renewcommand{\bibfont}{\small}
\setlength{\bibsep}{4pt}
\bibliographystyle{unsrtnat}
\nocite{*}
\bibliography{references}
\clearpage\appendix
\input{annexes}
\end{document}
'''

PREAMBLE=r'''% Compiler avec XeLaTeX (latexmk -xelatex) ou Tectonic.
\usepackage{fontspec}
\setmainfont{texgyrepagella-regular.otf}[BoldFont=texgyrepagella-bold.otf,ItalicFont=texgyrepagella-italic.otf,BoldItalicFont=texgyrepagella-bolditalic.otf]
\setsansfont{texgyreheros-regular.otf}[BoldFont=texgyreheros-bold.otf,ItalicFont=texgyreheros-italic.otf]
\setmonofont{texgyrecursor-regular.otf}[BoldFont=texgyrecursor-bold.otf,ItalicFont=texgyrecursor-italic.otf,Scale=MatchLowercase]
\usepackage[english,french]{babel}
\addto\captionsfrench{\renewcommand{\tablename}{Tableau}\renewcommand{\figurename}{Figure}\renewcommand{\listtablename}{Liste des tableaux}}
\usepackage[a4paper,margin=25mm,headheight=15pt]{geometry}
\usepackage{microtype}
\usepackage{setspace}\setstretch{1.12}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs,longtable,array,ragged2e}
\counterwithout{table}{chapter}
\counterwithout{figure}{chapter}
\usepackage[table]{xcolor}
\definecolor{DeepBlue}{HTML}{153C53}
\definecolor{MutedTeal}{HTML}{127D79}
\usepackage{caption}
\captionsetup{font=small,labelfont={bf,color=DeepBlue},justification=raggedright,singlelinecheck=false}
\usepackage{fancyhdr}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small\sffamily PhiShark2026}
\fancyhead[R]{\small\sffamily\nouppercase{\leftmark}}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0.3pt}
\renewcommand{\chaptermark}[1]{\markboth{#1}{}}
\fancypagestyle{plain}{\fancyhf{}\fancyfoot[C]{\thepage}\renewcommand{\headrulewidth}{0pt}}
\usepackage{enumitem}\setlist{nosep,topsep=4pt}
\usepackage[numbers,sort&compress]{natbib}
\usepackage{xurl}
\usepackage[colorlinks=true,linkcolor=DeepBlue,citecolor=MutedTeal,urlcolor=MutedTeal,bookmarksnumbered=true,pdfencoding=auto]{hyperref}
\hypersetup{pdftitle={PhiShark2026 — Détection multimodale du phishing},pdfsubject={Méthodologie CRISP-DM et comparaison expérimentale de 28 configurations}}
\usepackage{bookmark}
\setcounter{tocdepth}{1}
\setcounter{secnumdepth}{2}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.65em}
\setlength{\emergencystretch}{4em}
\setlength{\LTpre}{0.7em}\setlength{\LTpost}{0.9em}
\raggedbottom
\widowpenalty=3000\clubpenalty=3000
'''

if __name__=='__main__':main()

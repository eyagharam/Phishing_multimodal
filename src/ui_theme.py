"""Identité visuelle « poste d'analyste » : thème sombre, la couleur porte l'information.

Rouge = phishing, vert = bénin, ambre = indice à examiner, turquoise = action et sélection.
Signature : le tampon du verdict apposé sur la capture. Aucun calcul ici, uniquement de la présentation.
"""
import base64
from html import escape

BG='#0A0F14';SURFACE='#111A22';RAISED='#16222D';LINE='#1F2E3B';TEXT='#E6EDF3';MUTED='#8193A6'
ACCENT='#4FD1C5';LURE='#FF4D5E';VERIFIED='#2BD67B';AMBER='#F5B942'

CSS=f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=JetBrains+Mono:wght@400;600&family=Manrope:wght@400;500;600;700&display=swap');
:root{{--bg:{BG};--surface:{SURFACE};--raised:{RAISED};--line:{LINE};--text:{TEXT};--muted:{MUTED};--accent:{ACCENT};--lure:{LURE};--ok:{VERIFIED};--amber:{AMBER};}}
.stApp,.stApp p,.stApp li,.stApp label,.stApp input,.stApp textarea,.stApp button{{font-family:'Manrope',system-ui,sans-serif;}}
[data-testid="stIconMaterial"],.material-symbols-rounded{{font-family:'Material Symbols Rounded' !important;}}
.stApp{{background:radial-gradient(1200px 500px at 85% -10%,rgba(79,209,197,.07),transparent 60%),var(--bg);color:var(--text);}}
.block-container{{max-width:1180px;padding-top:3.4rem;padding-bottom:4rem;}}
.stAppDeployButton{{display:none;}}
h1,h2,h3,h4{{font-family:'Chakra Petch',sans-serif !important;color:var(--text) !important;letter-spacing:.01em;}}
h2,h3{{font-weight:600 !important;font-size:1.2rem !important;}}
.stApp p,.stApp li{{color:#C3CFDB;}}
[data-testid="stCaptionContainer"] p,.stCaption{{color:var(--muted) !important;font-size:.8rem !important;}}
code,.ps-mono{{font-family:'JetBrains Mono',ui-monospace,monospace;}}
/* Barre supérieure */
.ps-top{{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:4px 2px 14px;margin-bottom:12px;border-bottom:1px solid var(--line);}}
.ps-logo{{font-family:'Chakra Petch',sans-serif;font-weight:700;font-size:1.65rem;letter-spacing:.14em;color:var(--text);line-height:1;}}
.ps-logo span{{color:var(--accent);}}
.ps-sub{{font-family:'JetBrains Mono',monospace;font-size:.72rem;letter-spacing:.08em;color:var(--muted);text-transform:uppercase;margin-top:6px;}}
.ps-status{{font-family:'JetBrains Mono',monospace;font-size:.74rem;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:6px 12px;white-space:nowrap;}}
.ps-status i{{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:8px;vertical-align:middle;}}
/* Onglets */
.stTabs [role="tablist"]{{gap:2px;border-bottom:none;background:var(--surface);padding:5px;border-radius:12px;border:1px solid var(--line);}}
.stTabs [role="tab"]{{border-radius:8px;padding:6px 9px !important;height:auto;margin:0 !important;}}
.stTabs [role="tab"] p{{font-size:.84rem;color:var(--muted);font-weight:600;}}
.stTabs [aria-selected="true"]{{background:var(--raised);box-shadow:inset 0 -2px 0 var(--accent);}}
.stTabs [aria-selected="true"] p{{color:var(--text) !important;}}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{{display:none;}}
/* Formulaires, cartes, alertes */
[data-testid="stForm"]{{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:20px 22px;}}
.stTextInput input{{font-family:'JetBrains Mono',monospace;font-size:.92rem;background:var(--bg) !important;}}
.stButton button,[data-testid="stFormSubmitButton"] button{{border-radius:9px;font-weight:700;letter-spacing:.02em;}}
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"],.stButton button[kind="primary"]{{background:var(--accent);border-color:var(--accent);color:#04201D;}}
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"] p,.stButton button[kind="primary"] p{{color:#04201D !important;font-weight:700;}}
[data-testid="stFormSubmitButton"] button[kind="primaryFormSubmit"]:hover{{filter:brightness(1.08);box-shadow:0 0 18px rgba(79,209,197,.35);}}
[data-testid="stMetric"]{{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px;}}
[data-testid="stAlert"]{{border-radius:10px;}}
[data-testid="stAlert"] p{{font-size:.86rem;}}
[data-testid="stExpander"] details{{background:var(--surface);border:1px solid var(--line) !important;border-radius:12px;}}
[data-testid="stSidebar"]{{background:#0D141B;border-right:1px solid var(--line);}}
:focus-visible{{outline:2px solid var(--accent) !important;outline-offset:2px;}}
/* Anatomie de l'URL */
.ps-anatomy{{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:8px 0 12px;}}
.ps-anatomy .ps-url{{font-family:'JetBrains Mono',monospace;font-size:.98rem;word-break:break-all;color:var(--muted);}}
.ps-anatomy .ps-url b{{color:var(--text);background:rgba(79,209,197,.14);border-bottom:2px solid var(--accent);padding:1px 4px;font-weight:600;}}
.ps-anatomy small{{display:block;margin-top:6px;color:var(--muted);font-size:.76rem;}}
/* Capture + tampon (signature) */
.ps-evidence{{position:relative;border-radius:12px;overflow:hidden;border:1px solid var(--line);background:#000;}}
.ps-evidence img{{display:block;width:100%;height:auto;opacity:.92;}}
.ps-stamp{{position:absolute;right:3%;top:5%;transform:rotate(-8deg);padding:9px 16px 7px;border:3px solid currentColor;border-radius:6px;
  font-family:'Chakra Petch',sans-serif;font-weight:700;font-size:2.1rem;letter-spacing:.14em;line-height:1;text-align:center;
  background:rgba(10,15,20,.82);box-shadow:0 0 0 3px rgba(10,15,20,.82),0 0 28px currentColor;animation:ps-stamp .45s cubic-bezier(.2,1.6,.4,1) both;}}
.ps-stamp small{{display:block;font-family:'JetBrains Mono',monospace;font-size:.6rem;letter-spacing:.14em;font-weight:600;margin-top:5px;opacity:.85;}}
.ps-stamp.lure{{color:var(--lure);}} .ps-stamp.ok{{color:var(--ok);}}
@keyframes ps-stamp{{from{{opacity:0;transform:rotate(-8deg) scale(1.6);}}to{{opacity:1;transform:rotate(-8deg) scale(1);}}}}
@media (prefers-reduced-motion:reduce){{.ps-stamp{{animation:none;}}}}
.ps-caption{{font-size:.76rem;color:var(--muted);margin:6px 2px 0;}}
/* Verdict */
.ps-verdict{{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin:2px 0 12px;}}
.ps-verdict .v{{font-family:'Chakra Petch',sans-serif;font-weight:700;font-size:1.35rem;letter-spacing:.08em;}}
.ps-verdict .v.lure{{color:var(--lure);}} .ps-verdict .v.ok{{color:var(--ok);}}
.ps-verdict .s{{font-size:.84rem;color:var(--muted);}}
/* Pièces : scores par modalité */
.ps-pieces,.ps-clues{{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin-bottom:12px;}}
.ps-pieces h4,.ps-clues h4{{font-family:'Chakra Petch',sans-serif;font-weight:600;font-size:.8rem;letter-spacing:.14em;text-transform:uppercase;margin:0 0 10px;color:var(--muted) !important;}}
.ps-row{{display:grid;grid-template-columns:112px 1fr 50px;align-items:center;gap:10px;margin:9px 0;}}
.ps-row .name{{font-size:.86rem;color:var(--text);}}
.ps-row .val{{font-family:'JetBrains Mono',monospace;font-size:.8rem;text-align:right;color:var(--text);}}
.ps-track{{position:relative;height:8px;border-radius:5px;background:var(--raised);}}
.ps-fill{{position:absolute;left:0;top:0;bottom:0;border-radius:5px;}}
.ps-tick{{position:absolute;top:-4px;bottom:-4px;width:2px;background:var(--text);opacity:.6;}}
.ps-row.fusion{{border-top:1px dashed var(--line);padding-top:10px;margin-top:12px;}}
.ps-row.fusion .name{{font-weight:700;}}
.ps-legend{{font-size:.72rem;color:var(--muted);margin-top:8px;}}
/* Indices */
.ps-clue{{display:flex;gap:10px;align-items:flex-start;margin:7px 0;font-size:.88rem;color:var(--text);line-height:1.4;}}
.ps-dot{{flex:0 0 8px;height:8px;border-radius:50%;margin-top:.45em;}}
@media (max-width:760px){{.ps-logo{{font-size:1.3rem;}}.ps-status{{display:none;}}.ps-stamp{{font-size:1.4rem;}}.ps-row{{grid-template-columns:90px 1fr 46px;}}}}
</style>
"""


def topbar(engine_ready):
    color=VERIFIED if engine_ready else AMBER
    state='moteur multimodal prêt' if engine_ready else 'moteur multimodal indisponible'
    return (f"<div class='ps-top'><div><div class='ps-logo'>PHI<span>SHARK</span></div>"
            f"<div class='ps-sub'>détection multimodale du phishing · URL · HTML · capture · technique</div></div>"
            f"<div class='ps-status'><i style='background:{color};box-shadow:0 0 8px {color}'></i>{state}</div></div>")


def anatomy(url,host,registered):
    """URL dont le domaine enregistré est mis en évidence : c'est lui qui désigne le propriétaire réel."""
    url=str(url);host=str(host or '');registered=str(registered or '')
    if registered and host.endswith(registered) and host in url:
        start=url.index(host);prefix,rest=url[:start],url[start+len(host):]
        sub=host[:-len(registered)]
        if len(rest)>70:rest=rest[:70]+'…'
        body=f"{escape(prefix)}{escape(sub)}<b>{escape(registered)}</b>{escape(rest)}"
        note=f"Propriétaire réel : <b class='ps-mono'>{escape(registered)}</b>"
    else:
        body=escape(url);note='Propriétaire indéterminé (adresse IP ou nom inhabituel).'
    return f"<div class='ps-anatomy'><div class='ps-url'>{body}</div><small>{note}</small></div>"


def verdict(decision,source,score=None,threshold=None):
    kind='lure' if decision=='Phishing' else 'ok'
    detail=escape(source)+(f" · score <span class='ps-mono'>{score:.3f}</span> / seuil <span class='ps-mono'>{threshold:.3f}</span>" if score is not None else '')
    return f"<div class='ps-verdict'><span class='v {kind}'>{escape(decision.upper())}</span><span class='s'>{detail}</span></div>"


def stamped_capture(png,decision,source):
    kind='lure' if decision=='Phishing' else 'ok';label='PHISHING' if decision=='Phishing' else 'BÉNIN'
    data=base64.b64encode(png).decode()
    return (f"<div class='ps-evidence'><img src='data:image/png;base64,{data}' alt='Capture de la page analysée'>"
            f"<div class='ps-stamp {kind}' role='img' aria-label='Verdict : {label}'>{label}<small>{escape(source)}</small></div></div>")


def pieces(models,names):
    order=[k for k in ('URL','HTML','TEXT','TECH','IMAGE') if k in models]+[k for k in models if k.startswith('FUSION')]
    rows=[]
    for key in order:
        item=models[key];score=float(item['score']);threshold=float(item['threshold'])
        color=LURE if score>=threshold else VERIFIED
        cls='ps-row fusion' if key.startswith('FUSION') else 'ps-row'
        label={'URL':'URL','HTML':'HTML','TEXT':'Texte','TECH':'Technique','IMAGE':'Capture'}.get(key,'Fusion')
        rows.append(f"<div class='{cls}'><span class='name'>{label}</span><div class='ps-track' title='{escape(names.get(key,key))}'>"
                    f"<div class='ps-fill' style='width:{max(score*100,1.5):.1f}%;background:{color};box-shadow:0 0 10px {color}66'></div>"
                    f"<div class='ps-tick' style='left:{threshold*100:.1f}%'></div></div><span class='val'>{score:.3f}</span></div>")
    return ("<div class='ps-pieces'><h4>Scores par modalité</h4>"+''.join(rows)+
            "<div class='ps-legend'>Trait vertical : seuil · rouge = au-delà du seuil</div></div>")


def clues(evidence,visual):
    colors={'phishing':LURE,'bénin':VERIFIED,'neutre':AMBER}
    items=list(evidence or [])
    if visual:
        brand=visual.get('brand') or 'aucune'
        items.append(dict(indice=f"Marque reconnue sur la capture : {brand} ({visual.get('brand_prob',0):.0%})",sens='neutre'))
    if not items:items=[dict(indice='Aucun indice particulier.',sens='neutre')]
    body=''.join(f"<div class='ps-clue'><span class='ps-dot' style='background:{colors.get(i['sens'],AMBER)};box-shadow:0 0 6px {colors.get(i['sens'],AMBER)}'></span><span>{escape(i['indice'])}</span></div>" for i in items)
    return "<div class='ps-clues'><h4>Indices</h4>"+body+"</div>"

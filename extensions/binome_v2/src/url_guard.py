"""Garde-fou URL fondé sur des règles explicites, indépendant du modèle U1.

Pourquoi : U1 a appris une association « marque connue dans l'URL => phishing »
à cause de la composition de PhiShark2026 (bénins = domaines peu connus,
phishing = imitations de marques). Il classe donc à tort les vrais sites des
marques. Ce module applique deux règles transparentes avant le modèle :

* domaine reconnu : le domaine enregistré figure dans le top 10 000 Tranco
  (ou parmi les domaines officiels d'une marque), hors plateformes
  d'hébergement partagé, contenus utilisateurs et raccourcisseurs ;
* usurpation de marque : une marque surveillée apparaît dans le nom d'hôte
  alors que le domaine enregistré n'appartient pas à cette marque.

Sinon, le verdict est « neutre » et la décision revient aux modèles.
Aucune requête réseau n'est effectuée.
"""
from functools import lru_cache
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
RESOURCES=ROOT/'resources'
TRANCO_FILE=RESOURCES/'tranco_top10k.txt'
LISTS_FILE=RESOURCES/'url_guard_lists.json'

# Substitutions visuelles fréquentes (paypa1, g00gle, rnicrosoft, аpple cyrillique).
HOMOGLYPHS=str.maketrans({'0':'o','1':'l','3':'e','4':'a','5':'s','7':'t','@':'a','$':'s',
    'а':'a','е':'e','о':'o','р':'p','с':'c','х':'x','у':'y','і':'i','ј':'j','ԁ':'d','ɡ':'g','ӏ':'l'})
IPV4=re.compile(r'^\d{1,3}(\.\d{1,3}){3}$')


@lru_cache(maxsize=1)
def _extractor():
    import tldextract
    # Liste PSL embarquée (aucun téléchargement) ; les suffixes privés séparent les locataires
    # d'une plateforme (evil.github.io n'hérite pas de la réputation de github.io).
    return tldextract.TLDExtract(suffix_list_urls=(),include_psl_private_domains=True,cache_dir=None)


@lru_cache(maxsize=1)
def trusted_domains():
    domains=set()
    for line in TRANCO_FILE.read_text(encoding='utf-8').splitlines():
        if line and not line.startswith('#'):domains.add(line.split(',',1)[1].strip().lower())
    return frozenset(domains)


@lru_cache(maxsize=1)
def lists():
    data=json.loads(LISTS_FILE.read_text(encoding='utf-8'))
    return dict(hosting=frozenset(data['hosting_platforms']),user_content=frozenset(data['user_content_hosts']),
                shorteners=frozenset(data['shorteners']),brands=data['brands'])


def _under(host,domains):
    return any(host==d or host.endswith('.'+d) for d in domains)


def _decode_label(label):
    if label.startswith('xn--'):
        try:label=label.encode('ascii').decode('idna')
        except UnicodeError:pass
    label=unicodedata.normalize('NFKD',label)
    return ''.join(c for c in label if not unicodedata.combining(c))


def _variants(label):
    """Formes comparables d'un label : brute, sans tirets et après homoglyphes."""
    label=_decode_label(label.lower())
    out=set()
    for text in (label,label.translate(HOMOGLYPHS).replace('rn','m').replace('vv','w')):
        tokens=[t for t in re.split(r'[^a-z0-9]+',text) if t]
        out.update(tokens)
        out.add(''.join(tokens))
    return out


def _brand_in(tokens,brand,mode):
    if mode=='exact':return brand in tokens
    if mode=='prefix':return any(t.startswith(brand) for t in tokens)
    return any(t.startswith(brand) or t.endswith(brand) for t in tokens)


def check_url(url,*,use_tranco=True):
    """Retourne verdict ('trusted'|'impersonation'|'neutral'), domaine, raisons et indices."""
    text=str(url).strip()
    parsed=urlsplit(text if '://' in text else 'https://'+text)
    host=(parsed.hostname or '').lower().rstrip('.')
    signals=[];reasons=[]
    result=dict(verdict='neutral',host=host,registered_domain='',brand=None,reasons=reasons,signals=signals)
    if not host:
        reasons.append('Nom d’hôte absent.');return result
    if IPV4.match(host) or ':' in host:
        signals.append('Adresse IP à la place d’un nom de domaine.')
        reasons.append('Aucune réputation de domaine applicable à une adresse IP.');return result
    if '@' in parsed.netloc:signals.append('Caractère @ dans l’autorité de l’URL (masquage possible de la vraie destination).')
    if any(label.startswith('xn--') for label in host.split('.')):signals.append('Nom de domaine internationalisé (punycode).')
    parts=_extractor()(host)
    registered=parts.top_domain_under_public_suffix if hasattr(parts,'top_domain_under_public_suffix') else parts.registered_domain
    result['registered_domain']=registered
    if parts.subdomain.count('.')>=3:signals.append('Nombre élevé de sous-domaines.')
    data=lists()
    # La racine d'une plateforme (wordpress.com, www.wordpress.com) est le site de l'entreprise ;
    # seuls les sous-domaines de ses utilisateurs n'héritent pas de sa réputation.
    hosting=_under(host,data['hosting']) and not any(host in (d,'www.'+d) for d in data['hosting'])
    user_content=_under(host,data['user_content'])
    if hosting:signals.append('Plateforme d’hébergement partagé : la réputation de la plateforme ne couvre pas ses utilisateurs.')
    if user_content:signals.append('Hôte de contenu déposé par des utilisateurs.')
    if _under(host,data['shorteners']):
        signals.append('Raccourcisseur d’URL : la destination réelle est inconnue.')
        reasons.append('Destination finale non vérifiable sans suivre la redirection.');return result
    trusted=use_tranco and registered in trusted_domains() and not hosting and not user_content
    official_of={d:b for b,spec in data['brands'].items() for d in spec['official']}
    if registered in official_of and not hosting and not user_content:trusted=True
    if trusted:
        result['verdict']='trusted'
        reasons.append(f'Domaine enregistré « {registered} » reconnu (top 10 000 Tranco ou domaine officiel d’une marque).')
        return result
    # Labels contrôlables par le titulaire : sous-domaines + domaine, jamais le suffixe public/privé
    # ni le nom de la plateforme d'hébergement elle-même (googleusercontent.com n'usurpe pas Google).
    labels=[l for l in parts.subdomain.split('.') if l]+([parts.domain] if parts.domain else [])
    platform=next((d for d in data['hosting'] if host.endswith('.'+d)),None) if hosting else None
    if platform:labels=[l for l in host[:-len(platform)].split('.') if l]
    tokens=set().union(*(_variants(l) for l in labels)) if labels else set()
    for brand,spec in data['brands'].items():
        if registered in spec['official']:continue
        if _brand_in(tokens,brand,spec.get('match','affix' if len(brand)>=5 else 'exact')):
            result.update(verdict='impersonation',brand=brand)
            reasons.append(f'La marque « {brand} » apparaît dans le nom d’hôte, mais « {registered or host} » '
                           f'n’est pas un domaine officiel ({", ".join(spec["official"][:3])}…).')
            return result
    path_tokens=set(re.split(r'[^a-z0-9]+',(parsed.path+' '+parsed.query).lower()))
    cited=[b for b in data['brands'] if b in path_tokens]
    if cited:signals.append('Marque citée dans le chemin ou les paramètres : '+', '.join(cited[:3])+'.')
    reasons.append('Ni domaine reconnu ni usurpation détectée : la décision revient aux modèles.')
    return result


GUARD_LABELS={'trusted':'Domaine reconnu','impersonation':'Usurpation de marque probable','neutral':'Aucune règle applicable'}


def final_decision(guard,fallback=None,fallback_name=''):
    """Combine le garde-fou et une décision de modèle (dict de InferenceEngine._decision)."""
    if guard['verdict']=='trusted':
        return dict(decision='Bénin',source='Garde-fou : '+GUARD_LABELS['trusted'],reasons=guard['reasons'])
    if guard['verdict']=='impersonation':
        return dict(decision='Phishing',source='Garde-fou : '+GUARD_LABELS['impersonation'],reasons=guard['reasons'])
    if fallback is None:return None
    return dict(decision=fallback['decision'],source='Modèle '+fallback_name,reasons=guard['reasons'])

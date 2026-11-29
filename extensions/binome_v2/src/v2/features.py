"""Extraction v2 : un passage par archive ZIP, sans réseau, sans exécuter de HTML/JavaScript.

Quatre familles de caractéristiques, toutes calculées sur la capture figée :
* url__*   : lexique et cohérence marque/domaine de l'URL cible ;
* html__*  : structure de la page (formulaires, mots de passe, actions externes, iframes…)
             et mentions de marques ; le texte visible est renvoyé à part (TF-IDF) ;
* tech__*  : 21 mesures historiques + âge du domaine, durée/âge du certificat, redirections ;
* auto__*  : mesures numériques génériques des JSON techniques (robuste au schéma exact).
Les clés susceptibles de porter le label ou la source sont exclues.
"""
from collections import Counter
import gzip
from html.parser import HTMLParser
import io
import json
import math
import re
from urllib.parse import urljoin,urlsplit
import zipfile

import numpy as np

from src.url_guard import check_url,lists,_extractor

HTML_LIMIT=4*2**20
TEXT_KEEP=4000
DEFINITIONS=(('dns','records','count'),('whois','creation_date','present'),('whois','expiration_date','present'),
    ('whois','registrar','present'),('whois','name_servers','count'),('ip_geo','ip','present'),('ip_geo','country_code','present'),
    ('ports','open_ports','count'),('tls_certificate','success','boolean'),('tls_certificate','issuer','present'),
    ('tls_certificate','subject','present'),('tls_certificate','subject_alternative_names','count'),('web_page','title','length'),
    ('web_page','description','length'),('web_page','detected_technologies','count'),('web_page','outgoing_links','count'),
    ('web_page','total_url_count','number'),('redirection','redirect_count','number'),('redirection','chain','count'),
    ('compliance_files','checked_files','count'),('compliance_files','found_files','count'))
# Fichiers/clés jamais utilisés : identité du scan, label, source, réputation, horodatages de collecte.
DENY_FILE=re.compile(r'label|source|feed|reput|threat|verdict|blocklist|blacklist|intel|metadata',re.I)
DENY_KEY=re.compile(r'label|source|phish|malic|verdict|threat|reput|black|block|feed|benign|categor|tag|score|'
                    r'scan|collect|timestamp|_at$|time|date|duration|id$|uuid|hash|sha|md5',re.I)
SUSPICIOUS=('login','log-in','signin','sign-in','verify','verification','secure','account','update','confirm','password',
            'banking','bank','webscr','support','unlock','suspend','billing','payment','wallet','recover','auth','validate')
FREE_CA=re.compile(r"let'?s ?encrypt|zerossl|cpanel|buypass|ssl\.com free|google trust|cloudflare",re.I)
DATE=re.compile(r'(19|20)\d\d-\d\d-\d\d')


def _entropy(text):
    if not text:return 0.
    counts=Counter(text);n=len(text)
    return -sum(c/n*math.log2(c/n) for c in counts.values())


def _date(value):
    """Première date lisible (str ISO, liste, epoch) -> numpy datetime64[s] UTC ou None."""
    if isinstance(value,(list,tuple)):value=value[0] if value else None
    if value is None or isinstance(value,bool):return None
    try:
        if isinstance(value,(int,float)):
            if 1e8<value<4e9:return np.datetime64(int(value),'s')
            if 1e11<value<4e12:return np.datetime64(int(value/1000),'s')
            return None
        match=re.search(r'(19|20)\d\d-\d\d-\d\d([T ]\d\d:\d\d(:\d\d)?)?',str(value))
        return np.datetime64(match.group(0).replace(' ','T'),'s') if match else None
    except (ValueError,OverflowError):return None


def _days(later,earlier):
    if later is None or earlier is None:return np.nan
    return float((later-earlier)/np.timedelta64(1,'D'))


def _find(obj,pattern,depth=0):
    """Première valeur dont la clé correspond au motif (recherche en profondeur limitée)."""
    if depth>3 or not isinstance(obj,dict):return None
    for key,value in obj.items():
        if re.search(pattern,str(key),re.I):return value
    for value in obj.values():
        if isinstance(value,dict):
            found=_find(value,pattern,depth+1)
            if found is not None:return found
    return None


def brand_tokens(text):
    return set(re.findall(r'[a-z0-9]+',str(text).lower()))


def brands_in(tokens):
    return [b for b in lists()['brands'] if b in tokens]


def official(brand,registered):
    return registered in lists()['brands'][brand]['official']


def url_features(url):
    text=str(url or '').strip()
    parsed=urlsplit(text if '://' in text else 'https://'+text)
    host=(parsed.hostname or '').lower();path=parsed.path or '';query=parsed.query or ''
    guard=check_url(text,use_tranco=False) if host else dict(verdict='neutral',registered_domain='',signals=[])
    parts=_extractor()(host) if host else None
    low=(host+path+'?'+query).lower()
    return {
        'url__length':len(text),'url__host_length':len(host),'url__path_length':len(path),'url__query_length':len(query),
        'url__host_dots':host.count('.'),'url__host_hyphens':host.count('-'),'url__host_digits':sum(c.isdigit() for c in host),
        'url__subdomain_depth':len([s for s in parts.subdomain.split('.') if s]) if parts else 0,
        'url__path_depth':len([s for s in path.split('/') if s]),'url__query_params':len([q for q in query.split('&') if q]),
        'url__digit_ratio':sum(c.isdigit() for c in low)/max(len(low),1),'url__host_entropy':_entropy(host),
        'url__special_chars':sum(low.count(c) for c in '@~_%=&'),'url__has_ip':float(bool(re.fullmatch(r'[\d.]+',host))),
        'url__has_at':float('@' in parsed.netloc),'url__punycode':float('xn--' in host),
        'url__suspicious_words':sum(w in low for w in SUSPICIOUS),
        'url__tld_length':len(parts.suffix) if parts else 0,
        'url__brand_impersonation':float(guard['verdict']=='impersonation'),
        'url__brand_in_path':float(any(s.startswith('Marque citée') for s in guard['signals'])),
        'url__hosting_platform':float(any('hébergement' in s for s in guard['signals'])),
        'url__shortener':float(any('Raccourcisseur' in s for s in guard['signals'])),
        # Popularité Tranco : signal réel mais susceptible de refléter la source des bénins -> ablation dédiée.
        'pop__trusted_domain':float(check_url(text)['verdict']=='trusted') if host else 0.,
    },guard.get('registered_domain','')


class PageParser(HTMLParser):
    def __init__(self,base,registered):
        super().__init__(convert_charrefs=True)
        self.base=base;self.registered=registered;self.depth=0;self.text=[];self.title=[];self.in_title=False
        self.c=Counter()

    def _external(self,url):
        if not url:return False
        absolute=urljoin(self.base,url);host=(urlsplit(absolute).hostname or '').lower()
        if not host:return False
        parts=_extractor()(host)
        reg=parts.top_domain_under_public_suffix if hasattr(parts,'top_domain_under_public_suffix') else parts.registered_domain
        return bool(reg) and reg!=self.registered

    def handle_starttag(self,tag,attrs):
        a={k.lower():(v or '') for k,v in attrs};c=self.c;c['tags']+=1
        if tag in ('script','style','noscript'):self.depth+=1
        if tag=='script':
            c['scripts']+=1
            if a.get('src'):c['scripts_external']+=self._external(a['src'])
        elif tag=='title':self.in_title=True
        elif tag=='form':
            c['forms']+=1;action=a.get('action','').strip()
            if not action or action in ('#','about:blank') or action.lower().startswith('javascript'):c['forms_action_empty']+=1
            elif self._external(action):c['forms_action_external']+=1
            if action.lower().startswith('mailto:'):c['forms_action_mailto']+=1
        elif tag=='input':
            kind=a.get('type','text').lower();c['inputs']+=1
            if kind=='password':c['inputs_password']+=1
            elif kind=='hidden':c['inputs_hidden']+=1
            elif kind=='email':c['inputs_email']+=1
            name=(a.get('name','')+' '+a.get('id','')+' '+a.get('placeholder','')).lower()
            if re.search(r'card|cvv|cvc|iban|expir|ssn|pin',name):c['inputs_financial']+=1
        elif tag=='iframe':
            c['iframes']+=1;style=a.get('style','').replace(' ','').lower()
            if 'display:none' in style or 'visibility:hidden' in style or a.get('width') in ('0','1') or a.get('height') in ('0','1'):
                c['iframes_hidden']+=1
        elif tag=='a':
            c['links']+=1;href=a.get('href','').strip().lower()
            if not href or href=='#' or href.startswith('javascript'):c['links_null']+=1
            elif self._external(href):c['links_external']+=1
        elif tag=='img':
            c['images']+=1
            if a.get('src') and self._external(a['src']):c['images_external']+=1
        elif tag=='link' and 'icon' in a.get('rel','').lower():
            c['favicon']+=1
            if self._external(a.get('href','')):c['favicon_external']+=1
        elif tag=='meta' and a.get('http-equiv','').lower()=='refresh':c['meta_refresh']+=1

    def handle_endtag(self,tag):
        if tag in ('script','style','noscript') and self.depth:self.depth-=1
        if tag=='title':self.in_title=False

    def handle_data(self,data):
        if self.in_title:self.title.append(data)
        if not self.depth:self.text.append(data)


def html_features(raw,url,registered):
    out={};text='';title=''
    if raw is None:return out,text,title
    parser=PageParser(url if '://' in str(url) else 'https://'+str(url),registered)
    try:parser.feed(raw.decode('utf-8',errors='replace'));parser.close()
    except Exception:out['html__parse_error']=1.
    c=parser.c
    text=' '.join(' '.join(parser.text).split());title=' '.join(' '.join(parser.title).split())
    for key in ('tags','scripts','scripts_external','forms','forms_action_empty','forms_action_external','forms_action_mailto',
                'inputs','inputs_password','inputs_hidden','inputs_email','inputs_financial','iframes','iframes_hidden','links',
                'links_null','links_external','images','images_external','favicon','favicon_external','meta_refresh'):
        out['html__'+key]=float(c[key])
    out['html__links_external_ratio']=c['links_external']/max(c['links'],1)
    out['html__links_null_ratio']=c['links_null']/max(c['links'],1)
    out['html__bytes']=float(len(raw));out['html__text_length']=float(len(text));out['html__title_length']=float(len(title))
    low=(title+' '+text[:20000]).lower()
    out['html__suspicious_words']=float(sum(low.count(w) for w in SUSPICIOUS))
    title_brands=brands_in(brand_tokens(title));text_brands=brands_in(brand_tokens(text[:20000]))
    out['html__brands_in_title']=float(len(title_brands));out['html__brands_in_text']=float(len(text_brands))
    # Cohérence marque/domaine : la page se PRÉSENTE (titre) comme une marque et aucune des marques
    # du titre n'appartient au domaine. Les marques simplement citées dans le texte (« Se connecter
    # avec Google ») ne suffisent pas.
    foreign=bool(title_brands) and not any(official(b,registered) for b in title_brands)
    out['html__title_brand_mismatch']=float(foreign)
    out['html__login_form_brand_mismatch']=float(c['inputs_password']>0 and foreign)
    return out,text[:TEXT_KEEP],title[:300]


def tech_features(data,scan_date):
    out={}
    for filename,field,operation in DEFINITIONS:
        value=data.get(filename,{}).get(field);result=np.nan
        if value is not None:
            if operation=='present':result=float(bool(value))
            elif operation=='boolean' and str(value).lower() in ('true','false','0','1'):result=float(str(value).lower() in ('true','1'))
            elif operation=='count':
                if isinstance(value,(list,dict)):result=float(len(value))
                elif isinstance(value,str) and field=='name_servers':result=float(len(value.split()))
            elif operation=='length' and isinstance(value,str):result=float(len(value))
            elif operation=='number':
                try:result=float(value) if float(value)>=0 else np.nan
                except (TypeError,ValueError):pass
        out[f'tech__{filename}_{field}_{operation}']=result
    whois=data.get('whois',{});tls=data.get('tls_certificate',{});redirect=data.get('redirection',{})
    created=_date(whois.get('creation_date'));expires=_date(whois.get('expiration_date'))
    out['tech__domain_age_days']=_days(scan_date,created)
    out['tech__domain_days_to_expiry']=_days(expires,scan_date)
    out['tech__domain_registration_years']=_days(expires,created)/365.25 if created is not None and expires is not None else np.nan
    start=_date(_find(tls,r'not_?before|valid_?from|start'));end=_date(_find(tls,r'not_?after|valid_?(to|until)|expir|end'))
    out['tech__cert_age_days']=_days(scan_date,start);out['tech__cert_validity_days']=_days(end,start)
    issuer=tls.get('issuer');issuer_text=json.dumps(issuer) if issuer is not None else ''
    out['tech__cert_free_ca']=float(bool(FREE_CA.search(issuer_text))) if issuer is not None else np.nan
    chain=redirect.get('chain')
    if isinstance(chain,list) and chain:
        hosts=[]
        for step in chain:
            url=step if isinstance(step,str) else (_find(step,r'^url$|location|target') if isinstance(step,dict) else None)
            if url:hosts.append((urlsplit(str(url) if '://' in str(url) else 'https://'+str(url)).hostname or '').lower())
        regs=set()
        for h in hosts:
            if h:
                p=_extractor()(h);regs.add(p.top_domain_under_public_suffix if hasattr(p,'top_domain_under_public_suffix') else p.registered_domain)
        out['tech__redirect_domains']=float(len(regs)) if hosts else np.nan
        out['tech__redirect_cross_domain']=float(len(regs)>1) if hosts else np.nan
    return out


def auto_features(data):
    """Mesures génériques (nombres, booléens, longueurs) des JSON techniques, profondeur 2."""
    out={}
    for filename,obj in data.items():
        if DENY_FILE.search(filename) or not isinstance(obj,dict):continue
        for key,value in obj.items():
            if DENY_KEY.search(str(key)):continue
            items=[(str(key),value)]
            if isinstance(value,dict):
                items+=[(f'{key}.{k}',v) for k,v in list(value.items())[:50] if not DENY_KEY.search(str(k))]
            for name,item in items:
                column=f'auto__{filename}__{re.sub(r"[^A-Za-z0-9_.]","_",name)[:60]}'
                if isinstance(item,bool):out[column]=float(item)
                elif isinstance(item,(int,float)):
                    if math.isfinite(item) and abs(item)<1e12:out[column]=float(item)
                elif isinstance(item,(list,dict)):out[column+'__len']=float(len(item))
                elif isinstance(item,str) and not DATE.search(item):out[column+'__len']=float(len(item))
    return out


def extract_one(task):
    """task = (scan_id, zip_path, target_url, scan_date_iso). Retourne un dict (jamais d'exception)."""
    scan_id,path,url,date_iso=task
    scan_date=_date(date_iso)
    row={'scan_id':scan_id,'error':''};data={};raw=None;image_ok=0.;image_w=np.nan;image_h=np.nan
    try:
        with zipfile.ZipFile(path) as archive:
            names=set(archive.namelist())
            for name in names:
                if name.startswith('data/') and name.endswith('.json') and archive.getinfo(name).file_size<8*2**20:
                    try:
                        value=json.loads(archive.read(name))
                        if isinstance(value,dict):data[name[5:-5]]=value
                    except (ValueError,UnicodeError):row['error']+='json;'
            if 'artifacts/page.html.gz' in names:
                try:
                    with archive.open('artifacts/page.html.gz') as member,gzip.GzipFile(fileobj=member) as stream:
                        raw=stream.read(HTML_LIMIT)
                except (OSError,EOFError):row['error']+='html;'
            if 'artifacts/screenshot.png' in names:
                try:
                    from PIL import Image
                    with Image.open(io.BytesIO(archive.read('artifacts/screenshot.png'))) as image:
                        image_w,image_h=float(image.width),float(image.height);image_ok=1.
                except Exception:row['error']+='image;'
    except (zipfile.BadZipFile,OSError) as error:
        row['error']+='zip:'+type(error).__name__
    feats,registered=url_features(url)
    row.update(feats);row['group']=registered or (urlsplit(str(url)).hostname or scan_id)
    html,text,title=html_features(raw,url,registered)
    row.update(html);row['text']=text;row['title']=title
    row.update(tech_features(data,scan_date));row.update(auto_features(data))
    row.update({'avail__url':float(bool(url)),'avail__html':float(bool(text)),'avail__image':image_ok,
                'avail__tech':float(bool(data)),'img__width':image_w,'img__height':image_h})
    return row

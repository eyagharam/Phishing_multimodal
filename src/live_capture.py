"""Capture live d'une page au format d'archive PhiShark (metadata.json, data/*.json, HTML, screenshot).

Usage (processus séparé, appelé par l'application) :
    python -m src.live_capture https://exemple.org capture.zip

Sécurité :
* navigateur headless Chromium isolé, profil jetable, téléchargements refusés, service workers bloqués ;
* adresses privées, locales ou réservées refusées (y compris après redirection) ;
* aucun formulaire soumis, aucun scan de ports.
Fidélité : le format reproduit celui de PhiShark2026, mais les mesures techniques sont une
approximation du scanner d'origine (RDAP au lieu de WHOIS, ports non mesurés, détection de
technologies simplifiée). Les écarts sont déclarés dans metadata.json.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import gzip
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import socket
import ssl
import sys
import time
from urllib.parse import urljoin,urlsplit
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))


def _extractor():
    import tldextract
    global _EXTRACT
    try:return _EXTRACT
    except NameError:
        _EXTRACT=tldextract.TLDExtract(suffix_list_urls=(),include_psl_private_domains=True,cache_dir=None);return _EXTRACT

COLLECTOR='phishark-live-capture-v1'
VIEWPORT={'width':1280,'height':720}
NAV_TIMEOUT_MS=20000
COMPLIANCE=('robots.txt','sitemap.xml','.well-known/security.txt','security.txt','humans.txt','ads.txt','app-ads.txt',
            'favicon.ico','.well-known/change-password','manifest.json')
TECHNOLOGIES={'WordPress':r'wp-content|wp-includes','jQuery':r'jquery','React':r'data-reactroot|react(\.production)?\.min\.js|__NEXT_DATA__',
    'Next.js':r'__NEXT_DATA__|/_next/','Vue.js':r'vue(\.min)?\.js|data-v-[0-9a-f]{6}','Angular':r'ng-version|angular(\.min)?\.js',
    'Bootstrap':r'bootstrap(\.min)?\.(css|js)','Google Analytics':r'google-analytics\.com|gtag\(|googletagmanager',
    'Cloudflare':r'cdn-cgi/|cloudflare','Shopify':r'cdn\.shopify\.com','Wix':r'wixstatic\.com|wix\.com','Squarespace':r'squarespace',
    'Font Awesome':r'font-?awesome','reCAPTCHA':r'recaptcha','PHP':r'\.php\b','Drupal':r'drupal','Joomla':r'joomla'}
USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'


def registered(host):
    p=_extractor()(host or '')
    return p.top_domain_under_public_suffix if hasattr(p,'top_domain_under_public_suffix') else p.registered_domain


def public_addresses(host):
    """Adresses IP du nom ; lève ValueError si l'une est privée, locale ou réservée (anti-SSRF)."""
    try:infos=socket.getaddrinfo(host,None,proto=socket.IPPROTO_TCP)
    except socket.gaierror:raise ValueError('Nom de domaine introuvable (DNS).') from None
    addresses=sorted({i[4][0] for i in infos})
    for a in addresses:
        ip=ipaddress.ip_address(a.split('%')[0])
        if not ip.is_global:raise ValueError('Adresse privée, locale ou réservée refusée pour des raisons de sécurité.')
    return addresses


def fetch_json(url,timeout=8):
    request=urllib.request.Request(url,headers={'User-Agent':'phishark-research-client','Accept':'application/rdap+json, application/json'})
    with urllib.request.urlopen(request,timeout=timeout) as response:return json.loads(response.read(2*2**20))


def rdap_domain(domain):
    data=fetch_json(f'https://rdap.org/domain/{domain}');out={}
    for event in data.get('events',[]):
        action=event.get('eventAction','')
        if action=='registration':out['creation_date']=event.get('eventDate')
        elif action=='expiration':out['expiration_date']=event.get('eventDate')
    for entity in data.get('entities',[]):
        if 'registrar' in entity.get('roles',[]):
            for item in (entity.get('vcardArray') or [None,[]])[1]:
                if item and item[0]=='fn':out['registrar']=item[3]
    out['name_servers']=[ns.get('ldhName','').lower() for ns in data.get('nameservers',[]) if ns.get('ldhName')]
    return out


def rdap_ip(ip):
    data=fetch_json(f'https://rdap.org/ip/{ip}');out={'ip':ip}
    if data.get('country'):out['country_code']=data['country']
    return out


def dns_records(host):
    import dns.resolver
    resolver=dns.resolver.Resolver();resolver.lifetime=5;records={}
    for kind in ('A','AAAA','CNAME','MX','NS','TXT','SOA'):
        try:records[kind]=[r.to_text() for r in resolver.resolve(host if kind not in ('MX','NS','SOA','TXT') else registered(host) or host,kind)]
        except Exception:pass
    return {'records':{k:v for k,v in records.items() if v}}


def tls_certificate(host):
    context=ssl.create_default_context()
    with socket.create_connection((host,443),timeout=6) as raw,context.wrap_socket(raw,server_hostname=host) as tls:
        cert=tls.getpeercert()
    flat=lambda rdn:{k:v for part in rdn for k,v in part}
    to_iso=lambda v:datetime.fromtimestamp(ssl.cert_time_to_seconds(v),timezone.utc).isoformat() if v else None
    return {'success':True,'issuer':flat(cert.get('issuer',())),'subject':flat(cert.get('subject',())),
            'subject_alternative_names':[v for k,v in cert.get('subjectAltName',()) if k=='DNS'],
            'not_before':to_iso(cert.get('notBefore')),'not_after':to_iso(cert.get('notAfter'))}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None


def compliance(base):
    opener=urllib.request.build_opener(NoRedirect)
    def check(path):
        try:
            with opener.open(urllib.request.Request(urljoin(base,'/'+path),headers={'User-Agent':USER_AGENT}),timeout=5) as r:
                return path if r.status==200 and r.read(1) else None
        except Exception:return None
    with ThreadPoolExecutor(5) as pool:found=[p for p in pool.map(check,COMPLIANCE) if p]
    return {'checked_files':list(COMPLIANCE),'found_files':found}


def page_measures(page,html,final_url):
    title=page.title() or ''
    description=page.evaluate("()=>{const m=document.querySelector('meta[name=\"description\" i]');return m?m.content:''}") or ''
    urls=page.evaluate("()=>[...document.querySelectorAll('[href],[src]')].map(e=>e.href||e.src).filter(Boolean)")
    reg=registered(urlsplit(final_url).hostname or '');links={'internal':[],'external':[],'mailto':[],'other':[]}
    for u in page.evaluate("()=>[...document.querySelectorAll('a[href]')].map(a=>a.href)"):
        scheme=urlsplit(u).scheme
        if scheme=='mailto':links['mailto'].append(u)
        elif scheme in ('http','https'):links['internal' if registered(urlsplit(u).hostname or '')==reg else 'external'].append(u)
        else:links['other'].append(u)
    technologies=[name for name,pattern in TECHNOLOGIES.items() if re.search(pattern,html,re.I)]
    return {'title':title,'description':description,'detected_technologies':technologies,'outgoing_links':links,
            'total_url_count':len(urls)}


def capture(url,out_path):
    from playwright.sync_api import sync_playwright
    from src.app_inference import validate_url
    url=validate_url(url);url=url if '://' in url else 'https://'+url
    host=urlsplit(url).hostname;addresses=public_addresses(host);started=time.perf_counter()
    notes=['Format PhiShark reproduit ; mesures techniques approximatives (RDAP, ports non mesurés, technologies simplifiées).']
    blocked=[]

    def guard(route):
        request=route.request
        if request.is_navigation_request():
            target=urlsplit(request.url).hostname or ''
            try:public_addresses(target)
            except ValueError:blocked.append(target);return route.abort()
        return route.continue_()

    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        context=browser.new_context(viewport=VIEWPORT,user_agent=USER_AGENT,accept_downloads=False,service_workers='block',
                                    ignore_https_errors=True,locale='fr-FR')
        page=context.new_page();page.route('**/*',guard)
        response=page.goto(url,timeout=NAV_TIMEOUT_MS,wait_until='domcontentloaded')
        try:page.wait_for_load_state('load',timeout=10000)
        except Exception:pass
        try:page.wait_for_load_state('networkidle',timeout=4000)
        except Exception:pass
        final_url=page.url;html=page.content();screenshot=page.screenshot(full_page=False,type='png')
        chain=[]
        request=response.request if response else None
        while request is not None:chain.insert(0,request.url);request=request.redirected_from
        web_page=page_measures(page,html,final_url);status=response.status if response else None
        context.close();browser.close()
    if blocked:raise ValueError('Redirection vers une adresse privée bloquée.')
    final_host=urlsplit(final_url).hostname or host
    jobs={'dns':lambda:dns_records(final_host),'whois':lambda:rdap_domain(registered(final_host)),
          'ip_geo':lambda:rdap_ip(addresses[0]),'tls_certificate':lambda:tls_certificate(final_host),
          'compliance_files':lambda:compliance(final_url)}
    data={'web_page':web_page,'redirection':{'redirect_count':max(len(chain)-1,0),'chain':chain or [url]}}
    with ThreadPoolExecutor(len(jobs)) as pool:
        futures={k:pool.submit(f) for k,f in jobs.items()}
        for name,future in futures.items():
            try:data[name]=future.result(timeout=30)
            except Exception as error:notes.append(f'{name} indisponible ({type(error).__name__}) : champ laissé absent.')
    html_gz=gzip.compress(html.encode('utf-8'))
    if status in (401,403,429,503):
        notes.append(f'Le site a répondu HTTP {status} : il peut bloquer les navigateurs automatisés ; '
                     'HTML et capture peuvent montrer une page de blocage plutôt que la vraie page.')
    metadata={'target':url,'final_url':final_url,'http_status':status,'collector':COLLECTOR,
              'captured_at':datetime.now(timezone.utc).isoformat(),'notes':notes,
              'artifacts':{'html':{'path':'artifacts/page.html.gz','sha256':hashlib.sha256(html_gz).hexdigest()},
                           'screenshot':{'path':'artifacts/screenshot.png','sha256':hashlib.sha256(screenshot).hexdigest()}}}
    with zipfile.ZipFile(out_path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('metadata.json',json.dumps(metadata,ensure_ascii=False))
        for name,value in data.items():z.writestr(f'data/{name}.json',json.dumps(value,ensure_ascii=False,default=str))
        z.writestr('artifacts/page.html.gz',html_gz);z.writestr('artifacts/screenshot.png',screenshot)
    return dict(ok=True,final_url=final_url,http_status=status,seconds=round(time.perf_counter()-started,1),notes=notes)


def main():
    if len(sys.argv)!=3:print(json.dumps(dict(ok=False,error='usage : python -m src.live_capture URL sortie.zip')));sys.exit(2)
    try:print(json.dumps(capture(sys.argv[1],sys.argv[2])))
    except Exception as error:
        message=str(error) if isinstance(error,ValueError) else f'Capture impossible ({type(error).__name__}).'
        print(json.dumps(dict(ok=False,error=message)));sys.exit(1)


if __name__=='__main__':main()

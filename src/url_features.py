"""General URL representations: no domain lists, reputation lookup or network access."""
from urllib.parse import urlsplit
from collections import Counter
import ipaddress
import numpy as np

def parts(value):
    p=urlsplit(str(value) if '://' in str(value) else '//'+str(value))
    return p

def normalized(value,drop_www=False):
    p=parts(value);host=p.netloc.lower()
    if drop_www and host.startswith('www.'):host=host[4:]
    return host+(p.path or '/').lower()+('?' + p.query.lower() if p.query else '')

def canonical_urls(values):return [normalized(u,True) for u in values]
def full_urls(values):return [normalized(u) for u in values]
def host_urls(values):return [(parts(u).hostname or '').lower().removeprefix('www.') for u in values]
def path_urls(values):return [((parts(u).path or '/')+('?' + parts(u).query if parts(u).query else '')).lower() for u in values]
def lexical_urls(values):
    rows=[]
    for u in values:
        p=parts(u);host=(p.hostname or '').lower().removeprefix('www.');path=p.path or '/';text=normalized(u,True)
        counts=Counter(text);entropy=-sum(n/len(text)*np.log2(n/len(text)) for n in counts.values())
        try:ipaddress.ip_address(host);ip=1
        except ValueError:ip=0
        rows.append([len(host),len(path),len(p.query),host.count('.'),host.count('-'),path.count('/'),
                     sum(c.isdigit() for c in host),sum(c.isdigit() for c in path),len(text),text.count('@'),
                     text.count('%'),entropy,ip,int(path=='/' and not p.query)])
    return np.asarray(rows,dtype=np.float32)

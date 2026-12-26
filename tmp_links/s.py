import re,urllib.request as U,urllib.parse as P,gzip,collections,concurrent.futures as cf,html
UA={'User-Agent':'Mozilla/5.0 (compatible; LIL-link-check/1.0; +https://legasinstitute.com)','Accept-Language':'en'}
def get(u,n=20_000_000):
    b=U.urlopen(U.Request(u,headers=UA),timeout=40).read(n)
    return (gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b).decode('utf8','replace')
def sm(u,d=0):
    try:t=get(u)
    except Exception as e:print('sitemap',u,type(e).__name__,str(e)[:60]);return []
    L=re.findall(r'<loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</loc>',t)
    if '<sitemapindex' in t and d<2:
        o=[]
        for x in L[:60]:o+=sm(html.unescape(x),d+1)
        return o
    return [html.unescape(x) for x in L]
bad=[l.rstrip('\n').split('\t') for l in open('tmp_links/bad.tsv') if l.strip()]
H=collections.defaultdict(list)
for u,t in bad:H[P.urlsplit(u).netloc].append((u,t.replace('cited as: ','')))
def host(h):
    L=[]
    try:R=re.findall(r'(?im)^sitemap:\s*(\S+)',get(f'https://{h}/robots.txt'))
    except Exception:R=[]
    for s in (R or [f'https://{h}/sitemap.xml',f'https://{h}/sitemap_index.xml'])[:8]:L+=sm(s)
    return h,sorted(set(L))
S=set('the a an and or of for to in on with your how what is are in film blog www com html articles marketing guide'.split())
st=lambda w:re.sub(r'(ing|ers|er|ies|es|s|ion)$','',w)
W=lambda s:{st(w) for w in re.findall(r'[a-z0-9]+',s.lower()) if w not in S}
def title(u):
    try:
        t=get(u,300000);m=re.search(r'<title[^>]*>(.*?)</title>',t,re.S|re.I);return html.unescape(re.sub(r'\s+',' ',m[1])).strip()[:90] if m else '-'
    except Exception as e:return 'ERR '+str(e)[:40]
with cf.ThreadPoolExecutor(12) as ex:
    M=dict(ex.map(host,H))
for h,L in H.items():
    print('##',h,len(M[h]))
    X=[(x,W(P.urlsplit(x).path)) for x in M[h]]
    df=collections.Counter(w for _,w in X for w in w);n=len(X)+1
    for u,t in L:
        a=W(P.urlsplit(u).path);b=W(t);sc=[]
        for x,w in X:
            s=sum((2 if k in a else 1)/(1+df[k]/50) for k in w&(a|b))
            if s:sc.append((s/(1+.12*len(w)),x))
        c=[x for _,x in sorted(sc,reverse=True)[:4]]
        print('@@',u,'|',t[:80])
        for x in c:print('   ',x,'|',title(x))

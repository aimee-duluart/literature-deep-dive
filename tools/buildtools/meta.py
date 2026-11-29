# Per-issue metadata fetcher (Crossref / arXiv). Copy into issue-NNN/research/ and run there: python3 meta.py <doi> arXiv:<id> ... > meta.out  (merges into ./meta.json)
import sys, json, urllib.request, urllib.parse, re, concurrent.futures as cf
UA={"User-Agent":"LiteratureDeepDive/1.0 (mailto:<BOT_INBOX_ALIAS>)"}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode()
def cr(doi):
    try:
        m=json.loads(get("https://api.crossref.org/works/"+urllib.parse.quote(doi)))["message"]
        d=lambda k:"-".join(str(x) for x in m.get(k,{}).get("date-parts",[[None]])[0] if x) if m.get(k) else ""
        au=[(a.get("given","")+" "+a.get("family","")).strip() for a in m.get("author",[])]
        ab=re.sub(r"<[^>]+>","",m.get("abstract","") or "")
        return dict(doi=doi,title=(m.get("title") or [""])[0],authors=au,venue=(m.get("container-title") or [""])[0] or m.get("institution",[{}])[0].get("name","") if m.get("institution") else (m.get("container-title") or [""])[0],online=d("published-online"),print=d("published-print"),posted=d("posted"),created=d("created"),type=m.get("type"),abstract=ab)
    except Exception as e: return dict(doi=doi,error=str(e))
def ax(i):
    try:
        s=get("http://export.arxiv.org/api/query?id_list="+i)
        e=s.split("<entry>")[1]
        g=lambda t:re.sub(r"\s+"," ",re.search(r"<%s>(.*?)</%s>"%(t,t),e,re.S).group(1)).strip()
        return dict(doi="arXiv:"+i,title=g("title"),authors=re.findall(r"<name>(.*?)</name>",e),published=g("published"),updated=g("updated"),abstract=g("summary"))
    except Exception as e: return dict(doi=i,error=str(e))
ids=sys.argv[1:]
with cf.ThreadPoolExecutor(8) as ex:
    res=list(ex.map(lambda i: ax(i[6:]) if i.startswith("arXiv:") else cr(i), ids))
for r in res:
    out=json.load(open("meta.json")) if False else None
    print(json.dumps({k:(v if k!="abstract" else v[:1500]) for k,v in r.items()},ensure_ascii=False)); print()
import os
db=json.load(open("meta.json")) if os.path.exists("meta.json") else {}
for r in res: db[r["doi"]]=r
json.dump(db,open("meta.json","w"),ensure_ascii=False,indent=1)

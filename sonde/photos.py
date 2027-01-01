# Sonde (Claude, IA, 01/01/2027) : cherche sur Commons et Wikipédia des photos libres pour les cartes sans proposition.
import json,re,time,requests
S=requests.Session(); S.headers['User-Agent']='BolidexSonde/1.0 (https://github.com/Isaac-coffe/Bolidex)'
def q(h,**k):
    for n in range(5):
        try:
            r=S.get(f'https://{h}/w/api.php',params=dict(k,format='json',maxlag=5),timeout=30)
            if r.status_code==200 and 'error' not in r.json(): return r.json()
        except Exception as e: print(e)
        time.sleep(3*(n+1))
    return {}
out={}
for i,marque,nom,an,qid in json.load(open('sonde/cartes.json')):
    F={}
    m='Panhard' if 'Panhard' in marque else marque; n=re.sub(r'[«»]','',nom)
    for t in {f'{m} {n}',f'{m} {n.replace("Type","Typ")}',f'{m} "{n}" {an}'.strip()}:
        for x in q('commons.wikimedia.org',action='query',list='search',srnamespace=6,srlimit=12,srsearch=t).get('query',{}).get('search',[]): F[x['title']]='recherche'
    for x in q('commons.wikimedia.org',action='query',list='search',srnamespace=14,srlimit=5,srsearch=f'{m} {n}').get('query',{}).get('search',[]):
        for y in q('commons.wikimedia.org',action='query',list='categorymembers',cmtype='file',cmlimit=15,cmtitle=x['title']).get('query',{}).get('categorymembers',[]): F[y['title']]=x['title']
    if qid:
        e=q('www.wikidata.org',action='wbgetentities',ids=qid,props='sitelinks|claims').get('entities',{}).get(qid,{})
        for p in e.get('claims',{}).get('P18',[]):
            try: F['File:'+p['mainsnak']['datavalue']['value']]='P18'
            except KeyError: pass
        for s,v in e.get('sitelinks',{}).items():
            if not re.fullmatch(r'[a-z]{2,3}wiki',s): continue
            for p in q(s[:-4]+'.wikipedia.org',action='query',titles=v['title'],prop='images',imlimit=40).get('query',{}).get('pages',{}).values():
                for im in p.get('images',[]):
                    if re.search(r'\.jpe?g$|\.png$',im['title'],re.I): F['File:'+im['title'].split(':',1)[1]]='article '+s
    F={k:v for k,v in F.items() if re.search(r'\.(jpe?g|png|webp|tiff?)$',k,re.I) and not re.search('logo|icon|flag|drapeau',k,re.I)}
    T=list(F)[:80]; res=[]
    for k in range(0,len(T),40):
        for p in q('commons.wikimedia.org',action='query',titles='|'.join(T[k:k+40]),prop='imageinfo',iiprop='extmetadata|size').get('query',{}).get('pages',{}).values():
            if 'imageinfo' not in p: continue
            ii=p['imageinfo'][0]; em=ii.get('extmetadata',{})
            res.append([p['title'],F.get(p['title']),em.get('LicenseShortName',{}).get('value'),ii.get('width'),re.sub('<[^>]+>','',em.get('ImageDescription',{}).get('value',''))[:160]])
    out[i]=res; print(i,len(res),flush=True)
    json.dump(out,open('sonde/photos.json','w'),ensure_ascii=False,indent=0)

# Ajoute des résultats de recoupement : stdin = lignes "id|champ|ok ou nouvelle valeur JSON|url|note"
import json,sys,os
p='/home/claude/verif/resultats-catalogue.json'
R=json.load(open(p)) if os.path.exists(p) else {}
for line in sys.stdin:
    line=line.strip()
    if not line or line.startswith('#'): continue
    i,ch,v,url,*note=line.split('|')
    R.setdefault(i,{})[ch]={"v":v if v in ('ok','garde','vide') else json.loads(v),"url":url,"note":(note[0] if note else "")}
json.dump(R,open(p,'w'),ensure_ascii=False,indent=1)
print(len(R),'cartes')

"""python3 table_test.py <font.ttf> [out.json]: every spelling in the terms table (terms.py), each in three sentences; two of three must be right."""
import sys,re,json
import shaping as R;R.init(sys.argv[1])
from terms import SECTIONS
out=[];tot=[0,0]
for s,rows in SECTIONS:
    q=[]
    for term,ways,car,fam,show,dec,note in rows:
        new=[re.match(r'[a-z]+',x[2:])[0] for x in show if x[:2]=='N:']
        if new and fam!='*':fam='|'.join({'broiler':'broil'}.get(n,n) for n in new)
        W=[]
        for w in ways:
            good=read=0;ex=''
            for c in car.split('|'):
                t=c.replace('{}',w);a=c.index('{}');b=a+len(w)
                k,z=R.look(t);p=[n for i,n in z if a-1<=i<b]
                hard=not re.search(r'\d|[½¼¾]| ',w) or term in('Room temperature','Medium','Medium-low','Medium-high','Low','High','Grill heat','Oven in words','Broiler','Mixer and blender speed','Microwave power','Slow cooker','Simmer','Boil','Pressure cooker')
                on=[k[i] for i in range(a,b) if t[i].isalnum() and not re.fullmatch('of|the|a|an|on|and|very|cool' if hard else 'of|the|a|an|at|least|up|to|about|or|on|and|per|each|other|under|plus|every|side|fan|convection|large|medium|small|big|extra|generous|good|about|around|roughly|approx|almost|no|more|than|so|between|another|longer|additional|last|first|juice|zest|lemon|limes|juiced|internal|temperature|very|cool',next(m[0] for m in re.finditer(r"[\w½¼¾⅓⅔]+",t) if m.start()<=i<m.end()).lower())]
                r=not any(k[a:b]) if show==['plain'] else all(on) and bool(on)
                g=bool(p and all(re.match(fam,n) for n in p)) if fam and fam!='*' else True if fam else not p
                read+=r;good+=r and g
                if not(r and g):ex=ex or ''.join('*'*(k[i])+t[i] for i in range(len(t)))+' '+str(p)
            W.append([w,int(good>=2),int(read>=2),ex if good<2 else ''])
            tot[0]+=good>=2;tot[1]+=1
        q.append([term,W,show,dec,note]);
        print(f"{dec:5} {term:26} {sum(w[1] for w in W)}/{len(W)} miss:",', '.join(w[0]+('' if not w[2] else '(glyph)') for w in W if not w[1]))
    out.append([s,q])
print(tot,sum(len(r) for _,r in SECTIONS));len(sys.argv)>2 and json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)

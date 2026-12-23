"""Labels made under the 2026-12-23 guide: only the steps where both labellers said exactly the same."""
import json,re,random,os
LAB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'labels/')
CL='athsc'
def parse(l):
    t='';lab=[];cur=0;i=0;l=l.strip()
    while i<len(l):
        if l[i]=='{' and l[i+2:i+3]==':' and l[i+1] in CL:cur=CL.index(l[i+1])+1;i+=3;continue
        if l[i]=='}' and cur:cur=0;i+=1;continue
        t+=l[i];lab.append(cur);i+=1
    return t,lab
def rows(f):return [json.loads(l) for l in open(LAB+f)]
def agreed():
    A=dict(rows('lab.one.jsonl'));return [b for s,b in rows('lab.two.jsonl') if b is not None and A.get(s)==b]
def style():                                            # steps written in the site's own house style
    A=dict(rows('lab.one5.jsonl'));return [b for s,b in rows('lab.two5.jsonl') if b is not None and A.get(s)==b]
def clipped():                                          # short lines: times in every form, and numbers that count something else
    A=dict(rows('lab.one6.jsonl'));return [b for s,b in rows('lab.two6.jsonl') if b is not None and A.get(s)==b]
def full():                                             # whole recipes full of look-alikes (the practice set; the test set is full_test.json, never loaded here)
    A=dict(rows('lab.oneP.jsonl'));f=lambda b:[0 if x==5 else x for x in parse(b)[1]]
    return [b for s,b in rows('lab.twoP.jsonl') if b is not None and A.get(s) and f(A[s])==f(b)]
def load():
    S=agreed();random.Random(5).shuffle(S);P=[parse(l) for l in S];Q=[parse(l) for l in style()];random.Random(6).shuffle(Q);R=[parse(l) for l in clipped()];random.Random(7).shuffle(R);T=[parse(l) for l in full()];random.Random(8).shuffle(T)
    return P[700:]+Q[300:]*3+R[200:]*4+T[80:]*12,P[:700]+Q[:300]+R[:200]+T[:80]
gold=lambda:[parse(l) for l in sorted(set(agreed()))[:200]]      # a quick look while training; the real recipe steps used for this are private and not in the repo

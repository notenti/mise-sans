"""Half-typed words the network should read as the word they are becoming: 'minu' is 'minutes', 'tabl' is 'tablespoons'."""
import re,collections,random,sys
import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/..',HERE+'/../tests']
TARGET='minutes seconds hours days weeks months cups tablespoons teaspoons tbsp tsp ounces pounds grams kilograms liters milliliters pints quarts gallons sticks cans jars packets inches centimeters degrees medium heat high low simmer boil overnight pinch dash splash drizzle handful cloves stalks sprigs slices pieces batches remaining temperature generous heaping scant speed setting power pressure until broiler couple several quarter another twelve fifteen twenty thirty forty fifty hundred'.split()
REAL=set('in an a i on or to of at the it is he she we be me my no so do go up us if by as am all and are but can for had has her him his how its let may new not now off old one our out own put run say see set she the too top try two use was way who why you wee pound second ounce gram hour minute day week month cup tablespoon teaspoon pint quart gallon stick jar packet inch slice piece clove stalk sprig batch degree hand card fort over even gene seven cent centi heap hi loaf lite quart slic pie tab tea table tables tease team dry sea sec spee press pow power temp temper couple coup sever bat bats cans car seat second dash gall kilo kilogram hundred hunt remain twelve inches grams gra quarters part jars pack'.split())
def table(words,counts):
    A={}
    UN=set('minutes seconds hours months cups tablespoons teaspoons tbsp tsp ounces pounds grams kilograms milliliters quarts gallons sticks inches centimeters degrees'.split())
    for t in TARGET:
        for n in range(3 if t in UN else 2 if t=='until' else 4,len(t)):
            p=t[:n]
            if p in REAL or p in A or p in words and counts.get(p,0)>3:continue
            A[p]=t
    A.update({'mi':'minutes','cu':'cups','da':'days','se':'seconds','ho':'hours','hou':'hours','te':'teaspoons','ta':'tablespoons','tb':'tbsp','ts':'tsp','ou':'ounces','po':'pounds','mo':'months','mon':'months','wee':'weeks','hea':'heat','med':'med','hig':'high','cup':'cup','degr':'degrees','de':'degrees','gr':'grams','li':'liters','qu':'quarts','sti':'sticks'})
    return {k:v for k,v in A.items() if k!=v and k not in('med','cup')}

def load():
    import d4
    tr,_=d4.load();c=collections.Counter(w for t,_ in tr for w in re.findall(r"[a-z']+",t.lower()));return table(set(w for w,k in c.items() if k>3),c)
def bake(src,dst):
    """write the half-words into the font's word table, each with the code of the word it is becoming"""
    import numpy as np,reader
    T=reader.load(src);W=T['words'].tolist();code=T['code'].tolist();ix=dict(T['index']);T.pop('index');T['index']=ix
    for k,v in load().items():
        q=reader.code(T,v)
        if k in ix:code[ix[k]]=q
        else:W.append(k);code.append(q)
    T.pop('index');T['words']=np.array(W);T['code']=np.array(code,np.int16);np.savez_compressed(dst,**T)
if __name__=='__main__':bake(*sys.argv[1:3])

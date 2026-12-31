from collections import Counter
import ivy50620a as old
def packed(s):
 t=old.alkmini(s)
 rules,body=t.split('Z::[]')
 parts=body[5:-2].split(old.D)
 assert body.startswith('Q[Z$]') and len(parts)==2
 alphabet='KLMNOPRSTUVWYghijklmnopqrstuwz'
 meaning={c:c for c in 'xy+-<>^v&0123456789'}
 meaning.update(zip('ABCDEFGHIJ','0123456789'))
 for token in alphabet:
    pairs=Counter()
    for p in parts:pairs.update(zip(p,p[1:]))
    if not pairs:break
    (a,b),count=pairs.most_common(1)[0]
    if count<12:break
    meaning[token]=meaning[a]+meaning[b]
    parts=[p.replace(a+b,token) for p in parts]
    rules+=token+'::['+meaning[token]+']'
 return rules+'Z::[]Q[Z$]'+old.D.join(parts)+'ZQ'
wrap={}
labels={}
def register(reg):pass

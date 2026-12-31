"""Reduce escape expansion through Pike's built-in string replacement."""
from collections import Counter
import json
labels={}
def register(reg):pass
def pike(s):
    key='#'
    while key in s:key+='#'
    ops=[]
    quote=lambda val:json.dumps(val,ensure_ascii=False)
    # Sample repeated literal chunks separately from the dynamic slot.
    for width in (64,42,21,12,7):
        freq=Counter(s[i:i+width] for i in range(0,len(s)-width,29))
        for v,n in freq.most_common(48):
            if n<15 or key in v or any(c in v for c in '_'):continue
            if s.count(v)<128:continue
            marker=key+chr(65+len(ops))
            s=s.replace(v,marker)
            ops.append((marker,v))
            if len(ops)==26:break
        if len(ops)==26:break
    for size in (32,16,8,4,2,1):
        v='\\'*size
        if v not in s:continue
        marker=key+str(size.bit_length())
        s=s.replace(v,marker)
        ops.append((marker,v))
    expr=quote(s)
    for m,v in reversed(ops):
        rhs=quote('\\')+' * '+str(len(v)) if v=='\\'*len(v) and len(v)>1 else quote(v)
        expr='replace('+expr+','+quote(m)+','+rhs+')'
    return 'int main() { string text = '+expr+'; write("%s",text); return 0; }\n'
wrap={'pike':pike}

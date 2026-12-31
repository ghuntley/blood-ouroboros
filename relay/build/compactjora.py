"""Reduce repeated literal fragments with Jora's string replacement."""
from collections import Counter
import worldjsa
def literal(s):
    return '('+worldjsa.jora(s+'\n')[:-1]+')'
def output(s):
    assert s.endswith('\n')
    x=s[:-1]
    marker='G'
    while marker in x:marker+='G'
    ops=[]
    for size in (84,42,24,12,8,5):
        seq=Counter(x[i:i+size] for i in range(0,len(x)-size,11))
        for value,n in seq.most_common(130):
            if n<4 or marker in value or '_' in value or '$' in value:continue
            count=x.count(value)
            if count<32 or len(ops)>=64:continue
            token=marker+str(len(ops))+'z'
            if len(token)>=len(value):continue
            x=x.replace(value,token)
            ops.append((token,value))
    return literal(x)+''.join('.replace('+literal(token)+','+literal(value)+')' for token,value in reversed(ops))+'\n'
wrap={'jora':output}
labels={}
def register(reg):pass

"""Build the changing CSL segment with XLFormula's SUBSTITUTE calls."""
import lane36csl as base
marker='__INSERT_TABLE__'
symbols='1023456789abcdefX'
def instruction(c):
    n=ord(c)
    alt=n>57
    offset=n-(99 if alt else 52)
    copy='D'+('+' if offset>=0 else '-')*abs(offset)+'p'
    if alt:copy='~'+copy+'~'
    return copy[::-1]+'E'
codes={c:instruction(c) for c in symbols}
def encode(d):
    return ''.join(map(codes.__getitem__,d))
def csl(s):
    if marker not in s:return base.csl(s)
    a,b=s.split(marker)
    seed=''.join(base.number(i)[::-1]+'E' for i in (99,52))
    return base.csl(a)[:-2]+seed+marker+base.csl(b)
def formula(s):
    assert s.endswith('\n') and '"' not in s
    if marker not in s:return '"'+s[:-1]+'"\n'
    pre,post=s[:-1].split(marker)
    expr='"'+marker+'"'
    for char,code in codes.items():
        expr='SUBSTITUTE('+expr+',"'+char+'","'+code+'")'
    return '"'+pre+'"&'+expr+'&"'+post+'"\n'
wrap={'csl':csl,'xlformula':formula}
labels={}
def register(reg):pass

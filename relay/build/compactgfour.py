"""Use Six10 string operations to rebuild repeated escapes before the next guest."""
import re
wrap={}
labels={}
def register(reg):pass
def six10(s):
    assert s.endswith('\n')
    x=s[:-1]
    prefix='vxv'
    while prefix in x:prefix+='v'
    ops=[]
    def key(i):
        return prefix+str(i)+'v'
    def repeated(m):
        n=len(m[0])
        return ''.join(key(i) for i in range(n.bit_length()) if n>>i&1)
    x=re.sub(r'\\+',repeated,x)
    for i in reversed(range(s.count('\\').bit_length())):
        if key(i) in x:
            ops.append(".replace('"+key(i)+"',chr(92)*"+str(1<<i)+")")
    for ch in sorted(set(c for c in x if c in "'\"" or c.isspace())):
        marker=prefix+'a'+str(ord(ch))+'v'
        x=x.replace(ch,marker)
        ops.append(".replace('"+marker+"',chr("+str(ord(ch))+"))")
    return "print('"+x+"'"+''.join(ops)+")\n"
wrap['six10']=six10

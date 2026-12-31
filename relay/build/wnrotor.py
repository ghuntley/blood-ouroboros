import re
def rotor(s):
    assert s.isascii()
    return ''.join(("'"+t[0]+'_'*(len(t)-1)) if t[0] in '"\\' else '"'+t+'"' for t in re.findall(r'"+|\\+|[^"\\]+',s))+'\n'
wrap={'rotor':rotor}
labels={'rotor':['Rotor','Original core and wheel subset / QuickJS']}
tests=[('67*','42'),('<34h>N','5\n'),('6&;~_+','12'),('23)4+','36'),(rotor('Hi"\\\n'),'Hi"\\\n')]
def register(reg):
    reg('rotor','qjs',['--std','--script','/tools/wnrotor.js'],tests,'github.com/quartata/rotor-lang/tree/f191cb05bdb4cef1af46e8a2921383b2a8c0584f')

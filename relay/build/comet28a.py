def encode(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '\r' not in s and '[' not in s and ']' not in s
    return '[e]=\n*[e]'+s[:-1]+'[e]\n'
wrap={'expansion':encode}
labels={'expansion':['Expansion','Parallel bracket substitution interpreter / CPython WASI']}
tests=[
 ('[x]=A\n[y]=[x][x]\n*[x][y]','AAA\n'),
 ('[0]=[1]\n[1]=2\n*[0] + [1]','2 + 2\n'),
 ('[]=y\n*[[]]','[y]\n'),
 ('[u]=[x][x]\n[x]=[o][o]\n[o]=Q\n*[u][u]','QQQQQQQQ\n'),
 ('[k]=\n*[k]hi[k]','hi\n'),
 ('[x]=[\n[y]=]\n[ab]=OK\n*[x]ab[y]','OK\n'),
 (encode('line  \n'),'line  \n')]
def register(reg):
    reg('expansion','python',['-B','/tools/comet28a/expansion.py'],tests,'esolangs.org/w/index.php?title=Expansion&oldid=138698')
payload='abc!?   \n'
bad=['[b]=t\nno star','[unclosed=0\n*x','[x]=[x]\n*[x]']

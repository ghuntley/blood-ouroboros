import json
def kerfscript(s):
    assert s.endswith('\n')
    return 'echo('+json.dumps(s[:-1]).replace(chr(39),r'\u0027').replace('|',r'\u007c').replace('<',r'\u003c')+');\n'
wrap={'kerfscript':kerfscript}
labels={'kerfscript':['KerfScript','Independent KerfScript 0.3 expression interpreter / CPython WASI']}
def register(reg):
    reg('kerfscript','python',['-B','/tools/spire48603a/kerf.py'],[
      ('function f(n)=n<=1 ? 1 : n*f(n-1); echo(f(5));','120\n'),
      ('for(i=[1:2:5]) echo(str("v",i^2));','v1\nv9\nv25\n'),
      ('rec={kind="chair",size=[3,5]}; echo(rec.kind,rec.size.y,rec.nope);','chair, 5, undef\n'),
      ('first="blue";second=first+"berry";echo(second);','blueberry\n'),
      (kerfscript('文_"\\\nX\n'),'文_"\\\nX\n')],'github.com/mylasertools/kerfscript/tree/260754cf8982f25981bdca4b82fee87e0f281f4b')

def elfe(s):
 return ''.join(('writeln' if l.endswith('\n') else 'write')+' "'+l.removesuffix('\n').replace('"','""')+'"\n' for l in s.splitlines(True))
wrap={'elfe':elfe}
labels={'elfe':['ELFE','ELFE scalar rewrite and integer subset / CPython WASI']}
def register(reg):
 reg('elfe','python',['-B','/tools/atlas31a.py'],[('units -> 7\nwriteln units * 6','42\n'),('x -> 15 - 3\nwriteln "x=", x, " ok: ", x > 10','x=12 ok: true\n'),('write "a""b"\nwriteln 2+3*4','a"b14\n')],'github.com/c3d/elfe')

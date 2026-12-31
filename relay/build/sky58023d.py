import json
def encode(s):
 a,b=s.split('__INSERT_TABLE__')
 return 'out:<"screen",cat:<'+json.dumps(a)+',cat:<"__INSERT_TABLE__",'+json.dumps(b)+'>>>'
controls=[('out:<"screen",int2string:(+:<3,*:<4,6>>)>','27'),('out:<"screen",cat:( [id,id]:"yo")>','yoyo'),('out:<"screen",int2string:(length:"data")>','4'),('out:([~"screen",id]:"ok")','ok')]
bad='out:<"screen",+:<1,"bad">>'
# registered
wrap={'fl23':encode}
labels={'fl23':['FL','FL application, sequences, construction, constants, arithmetic, string and screen primitives subset / CPython WASI']}
def register(reg):reg('fl23',"python",["-B","/tools/sky58023d.py"],controls,'theory.stanford.edu/~aiken/publications/papers/FL.pdf')

import json
def encode(s):
    assert s.endswith('\n') and s.isascii()
    literal=json.dumps(s[:-1]).replace('-','\\u002d').replace("'","\\u0027")
    return 'execute { writeln('+literal+'); }'
wrap={'ilogopl':encode}
labels={'ilogopl':['Optimization Programming Language','IBM ILOG OPL ranges, data and script execution subset / CPython WASI']}
controls=[('range R=1..4; int total=sum(i in R) i*i; execute { writeln(total); }','30\n'),
('int n=3; range S=2..n; execute { for(var j in S) writeln(j); }','2\n3\n'),
('int a=3*7; execute { writeln("twice=",2*a); }','twice=42\n'),
('range D=5..8; int mx=max(i in D) i+1; execute { writeln(mx); }','9\n'),
(encode('a-\'"\\\nY\n'),'a-\'"\\\nY\n')]
bad='int x="a"; execute { writeln(x); }'
def register(reg):
    reg('ilogopl','python',['-B','/tools/pulse20c.py'],controls,'public.dhe.ibm.com/software/products/Decision_Optimization/docs/pdf/opl_langref.pdf')

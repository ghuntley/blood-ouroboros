import json
def lamb(s):
    if s.endswith('\n') and not any(c in s[:-1] for c in '\n\r\\'):
        quoted=(' + '+repr('"')+' + ').join('"'+v+'"' for v in s[:-1].split('"'))
        if "'" not in s:quoted=repr(s[:-1])
        return quoted+'\n'
    assert s.endswith('\n') and s.isascii()
    return json.dumps(s[:-1]).replace(';','\\x3b')+'\n'
labels={'lamb':['Lamb','Independent Lamb function interpreter / CPython WASI']}
wrap={'lamb':lamb}
def register(reg):
    reg('lamb','python',['-B','/tools/nova03b/lamb.py'],[
      ('add:λx.λy.x+y\nh:2\nh:add(h,h)\nh','4\n'),
      ('square:λx.x*x\nsquare(square(3))','81\n'),
      ('power:λx.λy.Math.pow(x,y)\npower(2,10);','1024\n'),
      ('twice:λf.λx.f(f(x))\ninc:λx.x+1\ntwice(inc,40)','42\n'),
      (lamb('X"\\;\ny\n'),'X"\\;\ny\n')],'esolangs.org/w/index.php?title=Lamb&oldid=114811')

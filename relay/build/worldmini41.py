import json
def generate(s):
 return 'var 1..3: pick; constraint pick*pick = 4; solve satisfy; output [if fix(pick) = 2 then '+json.dumps(s,ensure_ascii=False)+' else "wrong" endif];\n'
wrap={'minizinc':generate}
labels={'minizinc':['MiniZinc','Original finite-domain subset / Python WASI']}
def register(reg):
 reg('minizinc','python',['-B','/tools/worldmini41.py'],[
 ('var 1..9: x; var 1..9: y; constraint x*y=42; constraint x<y; solve satisfy; output [show(x),":",show(y)];','6:7'),
 ('var 0..12: x; constraint x mod 3 = 1; solve maximize x; output [show(x)];','10'),
 ('var 1..5: n; constraint n>1; solve minimize n; output [if fix(n)=2 then "ok" else "bad" endif];','ok'),
 (generate('a"b\\c\n'),'a"b\\c\n')],'docs.minizinc.dev/en/stable/spec.html')

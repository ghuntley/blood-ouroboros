import json,re
def prolan(x):
    assert not any(c in x for c in '\r\n') and '!~!~!' not in x
    return '(!~!~!,'+x+')\n(,)\n!~!~!'
def d3(x):
    assert not any(c in x for c in '\n\t\r')
    return 'OUTPUT\t"'+x+'\tEND'
def rapid(x):
    escaped=re.sub(r'["\\\x00-\x1f]',lambda m:'\\%02X'%ord(m[0]),x)
    return mod('TPWrite "'+escaped+'";')
def mod(s):return 'MODULE Mod57\nPROC main()\n'+s+'\nENDPROC\nENDMODULE'
def den(s):return 'sample:\n  type: task\n  script:\n'+s
def denizen(x):
    return den('  - narrate "'+x.replace('<','<&lt>').replace('"','<&dq>').replace('\n','<n>')+'"')
wrap={'prolanm57':prolan,'tregex57':lambda x:json.dumps(x)+'&','d357':d3,
'algebroire':lambda x:'main := '+json.dumps(x),'denizen57':denizen,'rapid57':rapid}
info={
'prolanm57':('PROLAN/M','196448','Ordered substitution systems',[
 ('(ab,X)\n(X,Y)\n(,)\nabab','YY'),('(zz,Z)\n(Zz,Q)\n(,)\nzzz','Q'),('(aaa,a)\n(,)\naaaa','aa')],'(a,b)'),
'tregex57':('Turing complete regex','178698','Stack and component pattern matches',[
 ('"AB"#([A-Z])&&','ABAB'),('"first""second"&&','secondfirst'),('"abc123"#([0-9])&','123')],'&'),
'd357':('3D','58123','Directional grid, branches and integer variables',[
 ('INT\t0\t6\tMUL\t0\t7\tOUTPUT\tINT\t0\tEND','42'),
 ('DOWN\nOUTPUT\n"hi\nEND','hi'),('JUMP\tEND\tOUTPUT\t"OK\tEND','OK')],'UP'),
'algebroire':('Algebroire','198270','Arithmetic functions and strings',[
 ('square(x) := x*x\nmain := square(9)','81'),('main := 2+3*5','17'),('greet(n) := "hi " + n\nmain := greet("World")','hi World')],'main := unknown(1)'),
'denizen57':('DenizenScript','meta.denizenscript.com/Docs/Commands/narrate','Task script repeat and tag expansion',[
 (den('  - repeat 3:\n    - narrate "<[value]>"'),'123'),
 (den('  - narrate "A<n>B"'),'A\nB'),(den('  - repeat 3:\n    - narrate "abc"'),'abcabcabc')],den('  - execute bad')),
'rapid57':('RAPID','en.wikipedia.org/wiki/RAPID','ABB procedural arithmetic and pendant messages',[
 (mod('VAR num x := 3;\nx := x * 2;\nTPWrite "x="\\Num:=x;'),'x=6'),
 (mod('FOR i FROM 1 TO 3 DO\nTPWrite ""\\Num:=i;\nENDFOR'),'123'),
 (mod('TPWrite "a\\22b";'),'a"b')],mod('TPWrite x;'))}
labels={k:[v[0],v[2]+' / CPython WASI'] for k,v in info.items()}
def register(reg):
 for k,(name,ref,desc,tests,negative) in info.items():
    if ref.isdigit():ref='esolangs.org/w/index.php?title='+name.replace(' ','_')+'&oldid='+ref
    reg(k,'python',['-B','/tools/arc49757a.py',k],tests,ref)

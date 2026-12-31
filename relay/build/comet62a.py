import re
def fhidwfe(s):
    assert s.isascii()
    pieces=[]
    for i,p in enumerate(re.split(r"""(["'\\\x00-\x1f])""",s)):
        if not p:continue
        if len(p)<=8:pieces.extend('putchar$ '+str(ord(c))+'ub' for c in p)
        else:pieces.append('puts$ "'+p+'"')
    return ' '.join(pieces)+'\n'
def panda(s):
    assert s.endswith('\n')
    s=s[:-1]
    assert "'" not in s and '\\' not in s and '\n' not in s
    return "array{{'"+s+"'}}.join(',') nl\n"
wrap={'fhidwfe':fhidwfe,'panda':panda}
labels={'fhidwfe':['Fhidwfe','Fhidwfe prefix scalar and stdout subset / CPython WASI'],
        'panda':['Panda','Panda streams and aggregates subset / CPython WASI']}
refs={'fhidwfe':'github.com/devNegative-asm/Fhidwfe-Language/tree/7130569d91ed905f2e94716e667ec7645b0ae7e7',
      'panda':'rosettacode.org/wiki/Category:Panda'}
controls={
'fhidwfe':[
('v = * 6 7 puti$ v putln$','42\n'),
('i = 0 while < i 3 { putchar$ @ubyte + i 65 i = + i 1 }','ABC'),
('if = 3 % ! 2 5 { puts$ "yes" } { puts$ "no" }','yes'),
(fhidwfe('hello "x"\\yz\n'),'hello "x"\\yz\n')],
'panda':[
("array{{1..4.times(3)}}.join(',')",'3,6,9,12'),
('product{{1..5}}','120'),
('sum{{1..6.gt(3).sqr}}','77'),
("1..3.plus(2) nl",'3\n4\n5\n'),
(panda('Hello world!\n'),'Hello world!\n')]}
negative={'fhidwfe':'puti$ + 1','panda':'array{{1..3}}.nope(0)'}
def register(reg):
    for n in wrap:reg(n,'python',['-B','/tools/comet62a/'+n+'.py'],controls[n],refs[n])

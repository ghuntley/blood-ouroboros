import re,json
from urllib.parse import quote
def befreege(s):
 # push quote as 17 * 2, newline as decimal ten
 return ''.join({'"':'H2*','\n':'A'}.get(t,'"'+t+'"') for t in re.split('(["\n])',s) if t)+'o@'
def coffee(s):
 return 'create(cup)\ncup.attach('+json.dumps(s).replace("'",r'\u0027')+')\nconsole(cup)'
def teij(s):
 assert "'" not in s
 return 's, n{n}('+chr(96)+s+"')"
def gan(s):
 assert s.isascii()
 return '囸 『'+json.dumps(s)[1:-1]+'』\n操你妈'
wrap={'befreege':befreege,'interbasic33':lambda s:'READ '+json.dumps(s)+'\nDATA',
 'coffeeans33':coffee,'teijfop':teij,'ganpstf33':gan,'deephole33':lambda s:'?['+json.dumps(s)+']'}
records={
'befreege':('Befreege',178213,'eastbound string stack, arithmetic and extended hex',[
 ('GH+O@','33'),('"ABC"Ro@','CBA'),('2;BAD;4*O@','8')],'"oops@'),
'interbasic33':("'interbasic",188077,'variables, data stack, branches and labels',[
 ('READ 2\nREAD 3\nDATA 2\nDATA','23'),('VAR i = 9\nIF i ≡ 8 [ READ i ]\nDATA','9'),
 (':go\nREAD 0\n.go\nVAR i = 1\nVAR i ≡ 3\nUNLESS i = 1 [ READ i ]\nDATA','3')],'DATA'),
'teijfop':('TEIJFOP',154850,'bit tests, counters, counted loops and text',[
 ("s, xs, x{x}(`ab')","abab"),("0if0[`A']if1[`B']","A"),("1if1[◯]0if0[`x']","\nx")],"`missing"),
'coffeeans33':('Coffee is the answer',153644,'named space-joining string builders',[
 ('create(a)\na.attach("x")\na.attach("y")\nconsole(a)','x y'),
 ('create(a)\na.attach("A")\ncreate(b)\nb.attach("B")\nconsole(b)\nconsole(a)','BA'),
 ('create(a)\na.attach("1")\nconsole(a)\na.attach("2")\nconsole(a)','11 2')],'console(a)'),
'ganpstf33':('干！',166203,'integer variable arithmetic, characters and strings',[
 ('有个叫 X 的大混账\n我淦了 X\nX 操了你','-1'),
 ('有个叫 Y 的大混账\n我操了 Y\nY 操了 Y\nY 又操了 Y\nY 操了你','4'),
 ('囸 『abc\\n』\n操你妈\n囸 『def』','abc\n')],'我操了 X'),
'deephole33':('Deep🕳️',188576,'accumulator, stack, reversal and expressions',[
 ('+++^?[a]','6'),('下["abc"]?[警[上]]','cba'),('?[C["xyz"]*7]?[%[65]]','21A')],'?[上]')}
labels={k:[v[0],v[0]+' '+v[2]+' subset / CPython WASI'] for k,v in records.items()}
def register(reg):
 for k,(name,old,_,tests,bad) in records.items():
  ref='esolangs.org/w/index.php?title='+quote(name.replace(' ','_'))+'&oldid='+str(old)
  reg(k,'python',['-B','/tools/arc49733a/main.py',k],tests,ref)

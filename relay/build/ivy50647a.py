import json,re
def obj(x,expr='v',arg='',v='',out='writes'):
 return 'class Box(v)\nmethod readout('+arg+')\nreturn '+expr+'\nend\nend\nprocedure main()\nb := Box('+x+')\n'+out+'(b.readout('+v+'))\nend\n'
def unicon(s):
 parts=re.split(r'(\\{24,})',s)
 return obj(' || '.join('repl(char(92),'+str(len(p))+')' if i%2 else json.dumps(p) for i,p in enumerate(parts)))
def ingredient(s):return 'stdout('+json.dumps(s)+')'
def nulli(s):return 'РPPPP '+json.dumps(s)
def hyper(s):return 'p('+json.dumps(s)+')'
def hima(s):return 'བཤད '+json.dumps(s)
def guh(s):return 'guh '+json.dumps(s)+'\nguhguh'
wrap={fn.__name__+'ivy47':fn for fn in (unicon,ingredient,nulli,hyper,hima,guh)}
items=[
 ('Unicon','github.com/uniconproject/unicon/blob/652c27b4d37f3963fe12ab9784478f3e4a8ded39/tests/lib/class_static.icn','class field, method and output',[(unicon("a"+"\\"*45+"b"),"a"+"\\"*45+"b"),(obj('6' ,'v * n','n','7'),'42'),(obj('"xy"','v || v'),'xyxy'),(obj('99','v - 1',out='write'),'98\n')],obj('12','v * z')),
 ('Canonical ingredients-oriented language',109095,'ingredient consumption and nested vessels',[('byte b[4] = 5\nstdout(sum(b[4]))','20'),('unending byte a = 6\nstdout(a*a+a)','42'),('string label = "warm"\nstdout(label)','warm')],'byte b = 5\nstdout(b+b)'),
 ('Nullinullinull',168839,'five-symbol variable and prefix arithmetic',[('PPPPP a 6\nРPPPP PPPРР a 7','42'),('РPPPP PPPPР 5 9','14'),('РPPPP РPРPР 2 9','True')],'RPPPP 5'),
 ('HypertextingScript',190847,'heading and paragraph nodes with expression evaluation',[('h1(6*7)','42'),('const a = 4\np(a+1)\np(a*2)','58'),('div("ab"+"cd")','abcd')],'p(missing)'),
 ('Himalaya',185498,'Tibetan scalars, indexing and loops',[('བཤད ༦ * ༧','42'),('ཉར ཨང་ = ༠\nབསྐོར ཨང་ < ༣ {\nབཤད ཨང་\nཉར ཨང་ = ཨང་ + ༡\n}','012'),('ཉར ཡིག = "abc"\nབཤད ཡིག[༡]','b')],'བཤད ཨང་'),
 ('Guh',180279,'stack reversal, character codes and empty-stack loop',[('guh d l r o W 32 o l l e H\nguhguhguhguhguh\nguhguh','Hello World'),('guh 49 50 51\nguhguh\nguhguh','32'),('guh "end"\nguh 65\nguhguhguhguhguh\nguhguh','Aend')],'guhguh')]
labels={k:[item[0],item[0]+' '+item[2]+' subset / CPython WASI'] for k,item in zip(wrap,items)}
def register(reg):
 for k,(_,ref,_,tests,_) in zip(wrap,items):
  if type(ref)==int:ref='esolangs.org/w/index.php?oldid='+str(ref)
  reg(k,'python',['-B','/tools/ivy50647a/'+k[:-5]+'.py'],tests,ref)

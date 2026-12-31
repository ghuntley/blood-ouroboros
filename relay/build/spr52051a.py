import json,re
from html import escape
q=json.dumps
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def thrift(s):
 return 'const string body = '+q(s)+'; const string result = body;'
def sub(s):
 assert '\n' not in s and s and '@@remove@@' not in s
 return 'result: result marker end '+s+'@@remove@@\nmarker: marker end result @@remove@@\nend: end result marker zz\n'
def row(*cells):return json.dumps([list(cells)])+'\n'
def thyrd(s):return row({'text':s},{'text':''},{'op':'add'})
def ti(body):return 'relay()\nPrgm\n'+body+'\nEndPrgm\n'
def calc(s):
 parts=re.split('(["\n\r])',lf(s))
 return ti('Disp '+'&'.join('char('+str(ord(x))+')' if i%2 else '"'+x+'"' for i,x in enumerate(parts) if x))
def hb(body):return 'Sub button1_clicked()\n'+body+'\nEnd Sub\n'
def hbasic(s):
 return hb('\n'.join('Print "'+x.replace('"','""')+'"' for x in lf(s).split('\n')))
def rad(s):return 'holler('+q(lf(s))+')\n'
def b(kind,**inputs):
 def child(key,v):
  if isinstance(v,tuple):return '<field name="'+key+'">'+escape(v[0],quote=False)+'</field>'
  return '<value name="'+key+'">'+v+'</value>'
 return '<block type="'+kind+'">'+''.join(child(n,v) for n,v in inputs.items())+'</block>'
def txt(s):return b('text_multiline_text',TEXT=(s,))
def num(n):return b('math_number',NUM=(str(n),))
def app(s):return '<xml xmlns="https://developers.google.com/blockly/xml">'+s+'</xml>\n'
def ai(s):return app(b('text_join',ADD0=txt(s),ADD1=txt('')))
wrap={'ai2_51':ai,'radish51':rad,'hbasic51':hbasic,'ti8951':calc,'thyrd51':thyrd,'tsub51':sub,'thrift51':thrift}
defs={
 'ai2_51':("App Inventor for Android's visual block language",'Typed XML blocks and single-expression evaluation','ai2.appinventor.mit.edu/reference/blocks/text.html'),
 'radish51':('Radish','Bindings, arithmetic and holler','github.com/teo67/Radish/blob/master/README.md'),
 'hbasic51':('Hbasic','Button handler, locals, operators and Print','hbasic.sourceforge.net/examples/ex_var_types.html'),
 'ti8951':('TI-89 series','68k TI-BASIC calculator programs and string functions','tibasicdev.wikidot.com/68k:strings'),
 'thyrd51':('Thyrd','Grid cells, two selectable stacks and opcode captions','thyrd.org/thyrd/opcodes/'),
 'tsub51':('Textual SUBLEQ','String subtraction machine with final first-cell display','esolangs.org/w/index.php?title=Textual_SUBLEQ&oldid=140495'),
 'thrift51':('Thrift','IDL typed constant evaluation','thrift.apache.org/docs/idl')}
labels={n:[name,desc+' subset / CPython WASI'] for n,(name,desc,_) in defs.items()}
def op(n):return {'op':n}
def integer(n):return {'number':n}
tests={
 'ai2_51':[(app(b('math_add',NUM0=num(3),NUM1=b('math_multiply',NUM0=num(4),NUM1=num(5)))),'23'),(app(b('text_reverse',VALUE=txt('ice'))),'eci'),(app(b('text_length',VALUE=b('text_trim',TEXT=txt(' one ')))),'3')],
 'radish51':[('dig x plant 5\nx plant x*8+2\nholler(x)','42\n'),('d x p 19\nholler(x % 7)','5\n'),('dig n plant "foo"\nholler(n+"bar")','foobar\n')],
 'hbasic51':[(hb('Dim x As Integer\nx = 3\nPrint 4 + x * 2'),'10\n'),(hb('Dim s As QString\ns = "tea"\nPrint s'),'tea\n'),(hb('Print (8 - 3) * 2\nPrint 6'),'10\n6\n')],
 'ti8951':[(ti('6*7→x\nDisp x'),'42\n'),(ti('Disp mid("pliers",2,3)&char(33)'),'lie!\n'),(ti('Disp dim("12345")'),'5\n')],
 'thyrd51':[(row(integer(6),op('duplicate'),op('multiply')),'36'),(row(integer(5),integer(9),op('swap'),op('subtract')),'4'),(row(integer(3),op('select B'),integer(8),op('select A'),integer(7),op('add')),'10')],
 'tsub51':[('a: a b c banana\nb: b c a an\nc: c b a z','ba'),('a: a b c abc\nb: a c c bc\nc: c a b z','a'),('a: a b c x\nb: a c c x\nc: c b b zx','')],
 'thrift51':[('const i32 v=7;const list<i32> result=[v,2,v]','[7,2,7]'),('const string a="cat";const string b=a; const string result=b','cat'),('const bool t=true; const list<list<bool>> result=[[t,false],[t]]','[[true,false],[true]]')]}
bad={'ai2_51':app(b('text_reverse')),'radish51':'holler(undefined)','hbasic51':hb('Print unknown'),'ti8951':ti('Disp missing'),'thyrd51':row(op('duplicate')),'tsub51':'x: x y x a','thrift51':'const i32 result="not numeric";'}
def register(reg):
 for n,(_,_,ref) in defs.items():
  x='Hello "<&>!"\\\n' if n!='tsub51' else 'Hello world!'
  reg(n,'python',['-B','/tools/spr52051a/main.py',n],tests[n]+[(wrap[n](x),x)],ref)

import json
def b(body):return 'void test () { '+body+' }\n'
def g(body):
 return 'ОТДЕЛ Тест+;\nИСПОЛЬЗУЕТ Вывод ИЗ "...\\Отделы\\Обмен\\";\nПЕР х: ЦЕЛ;\nУКАЗ '+body+'\nКОН Тест.\n'
def withoutlf(s):
 assert s.endswith('\n')
 return s[:-1]
def k(*args):return json.dumps(list(args),ensure_ascii=False)+'\n'
def cms(s):
 assert '&END' not in s.split('\n')
 return '&BEGTYPE ALL\n'+withoutlf(s)+'\n&END\n'
def multi(s):return 'A←'+json.dumps(s,ensure_ascii=False)+'¶A∪""\n'
def bor(s):return b('puts('+json.dumps(withoutlf(s),ensure_ascii=False)+');')
def tav(s):return 'print '+json.dumps(withoutlf(s),ensure_ascii=False)+'\n'
def gla(s):return g('Вывод.Цепь('+json.dumps(s,ensure_ascii=False)+')')
wrap={'glagol51':gla,'cmsexec51':cms,'kaukatcr':lambda s:k(withoutlf(s),'.'),'bori51':bor,'tav51':tav,'multiset51':multi}
rc='rosettacode.org/wiki/'
defs={
'glagol51':('Glagol','Integer statements and text output',rc+'Balanced_ternary?oldid=419695#Glagol'),
'cmsexec51':('CMS EXEC','Extended record size and terminal directives','en.wikipedia.org/w/index.php?title=CMS_EXEC&oldid=1393369483'),
'kaukatcr':('kaukatcr','Linear execution rank and cell stack','github.com/enkiv2/misc/blob/master/ds-lib/kaukatcr.py'),
'bori51':('Bori','Typed local declaration syntax and expressions',rc+'Happy_numbers?oldid=421182#Bori'),
'tav51':('TAV','String operations and arithmetic',rc+'String_concatenation?oldid=422845#TAV'),
'multiset51':('Multi-Set Manipulator/String','Ordered multiset evaluation','esolangs.org/w/index.php?title=Multi-Set_Manipulator/String&oldid=195004')}
labels={id:[name,desc+' subset / CPython WASI'] for id,(name,desc,ref) in defs.items()}
tests={
'glagol51':[(g('х := 3 + 4 * 2; Вывод.ЧЦел("%d", х, 0, 0, 0)'),'11'),(g('х := 5; УВЕЛИЧИТЬ(х); Вывод.ЧЦел("%d", х, 0, 0, 0)'),'6'),(g('Вывод.Цепь("a"); Вывод.Цепь("b")'),'ab')],
'cmsexec51':[('&X = 6 * 7\n&TYPE &X\n','42\n'),('&A = 19\n&B = &A - 3\n&TYPE VALUE &B','VALUE 16\n'),('&TYPE YES\n&EXIT\n&TYPE NO','YES\n')],
'kaukatcr':[(k('7','6','*','.'),'42\n'),(k('2','8','swap','-','.'),'-6\n'),(k('xy','dup','+','.'),'xyxy\n')],
'bori51':[(b('int x = 8; x = x * 2; puts(x);'),'16\n'),(b('puts("aa"+str.newline+"bb");'),'aa\nbb\n'),(b('str x = "cat"; puts(x+"s");'),'cats\n')],
'tav51':[("x =: 'a'\nx =_ 'b'\nprint x __ 'c'",'ab c\n'),("print 2 + 4 * 10",'42\n'),("print 'x' nonl\nprint 19 %% 7",'x5\n')],
'multiset51':[('A←"hello"¶A∩"aeiou"','eo'),('«"ababcd"','abcd'),('"hello"\\"lo"','he'),('"ac"Δ"ab"','cb')]}
bad={'glagol51':g('у := 2'),'cmsexec51':'&BEGTYPE ALL\nx','kaukatcr':k('pop'),'bori51':b('puts(q);'),'tav51':'print foo','multiset51':'A∪B'}
def register(reg):
 for id,(_,_,ref) in defs.items():
  x='A<B! "xy"\\\n'
  reg(id,'python',['-B','/tools/ivy50651a/main.py',id],tests[id]+[(wrap[id](x),x)],ref)

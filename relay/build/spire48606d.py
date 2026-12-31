D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def number(n):
 if n<10:return str(n)
 if n<19:return '9'+str(n-9)+'0A'
 return number(n//8)+'82A'+str(n%8)+'0A'
names={c:number(i)+'F' for i,c in enumerate(alpha,4)}
defs=''.join(number(i)+'E'+number(ord(c))+'1FE' for i,c in enumerate(alpha,4))
def htable(s):return ''.join(names[c] for c in s)
def half(s):
 assert s.isascii()
 return defs+D.join(''.join(names.get(c,number(ord(c))+'1F') for c in a) for a in s.split(D))
def quote(s):return '['+'!['.join(s)+'!' if s else ''
def jello(s):return D.join(quote(t) for t in s.split(D))+']'
def pipeline(doc,expr):
 return "<p:declare-step xmlns:p='http://www.w3.org/ns/xproc' version='3.0'><p:output port='result'/><p:string-replace match='/' replace='"+expr+"'><p:with-input><p:inline><r>"+doc+"</r></p:inline></p:with-input></p:string-replace></p:declare-step>"
def xproc(s):
 l,r=s.split(D)
 assert r.endswith(']') and set(l+r)<=set('[]!0123456789ABCDEF')
 trans='ghijklmnopqrstuvw'
 expr='translate(.,"'+alpha+'","'+trans+'")'
 for letter,t in zip(alpha,trans):
  expr='replace('+expr+',"'+t+'","'+names[letter]+'")'
 prefix=l[1::3];suffix=r[:-1][1::3]
 assert quote(prefix)==l and quote(suffix)+']'==r
 return pipeline(D,'concat(replace(concat("'+prefix+'",'+expr+',"'+suffix+'"),"(.)","[$1!"),"]")')+'\n'
def table(s,n):
 q=htable(s)
 return quote(q) if n=='jello06' else q
wrap={'xproc06':xproc,'jello06':jello,'halforth':half}
labels={'xproc06':['XProc','XProc 3.0 inline XML and XPath document replacement subset / QuickJS'],'jello06':['Jello','Jello two-stack circular instruction evaluator / QuickJS'],'halforth':['Halforth','Halforth arithmetic, tape, procedures and conditional evaluator / QuickJS']}
examples={
 'xproc06':[(pipeline('abc','upper-case(.)'),'ABC'),(pipeline('abcc','replace(.,"c","X")'),'abXX'),(pipeline('aa','concat("go",translate(.,"a","1"))'),'go11'),(pipeline('TAU','lower-case(.)'),'tau')],
 'jello06':[('13+!]','4'),('[a{(?!!]','aa'),('2~!]','-2'),('/![j!]','j'),('[a[b+!]','ba')],
 'halforth':[('672A0F','42'),('4E22AE74F0F','14'),('0B40FD50F','5'),('379A30190AA0F','7'),('1B91A0FD','')]}
examples['halforth'][-1]=('1B911A0FD','8')
def register(reg):
 for n,url in [('halforth','esolangs.org/wiki/Halforth'),('jello06','esolangs.org/wiki/Jello'),('xproc06','spec.xproc.org/3.0/steps/')]:
  reg(n,'qjs',['--std','--script','/tools/spire48606d-'+n+'.js'],examples[n],url)

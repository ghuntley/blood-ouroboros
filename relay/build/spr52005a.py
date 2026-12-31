import json,re
from urllib.parse import quote
def atlas(s):
 assert s.isascii()
 p=lambda t:'printsymbol('+str(ord(t))+')' if t in (';',' ','\n','\r','\t') else 'caption'+t
 return 'begin;'+';'.join(p(t) for t in re.split(r'([;\s])',s) if t)+';endofprogram\n'
def kite(s):return 'word = '+json.dumps(s)+';\nword|print;\n'
def neuron(s):return 'msg = '+json.dumps(s)+';\nprintf("%s",msg);\n'
def kq(s):
 return '(tell :sender a :receiver b :language KIF :content (note 1 '+json.dumps(s)+'))\n(ask-one :sender b :receiver a :language KIF :content (note 1 ?x))\n'
def oriel(s):
 return 'UseCaption("Relay")\nWinGetActive(name$)\nMessageBox(OK, 1, INFORMATION, "'+s.replace('"','""')+'", name$, answer)\n'
def wam(s):
 return "put_variable X1,A1\nget_constant '"+s.replace("'","''")+"',A1\nproceed\n"
def yql(s):
 t=quote('"'+s.replace('"','""')+'"',safe='!$&()*+,-./:;=@_~')
 return "select v from csv where url='data:text/csv,"+t+"' and columns='v'\n"
wrap=dict(atlas05=atlas,kite05=kite,neuronc05=neuron,kqml05=kq,oriel05=oriel,wam05=wam,yql05=yql)
labels={
'atlas05':['Atlas Autocode','Caption, integer variables and print symbol / Python WASI'],
'kite05':['Kite','Assignment, methods, split and integer conversion / Python WASI'],
'neuronc05':['NeuronC','Construction-mode expressions and printf / Python WASI'],
'kqml05':['Knowledge Query and Manipulation Language','Local agent tell and ask-one with KIF terms / Python WASI'],
'oriel05':['Oriel','Headless active window state and dialogs / Python WASI'],
'wam05':['WAM','Warren machine registers and logical variable unification / Python WASI'],
'yql05':['YQL','CSV projection with embedded data URIs / Python WASI']}
refs=['history.dcs.ed.ac.uk/archive/docs/atlasautocode.html','rosettacode.org/wiki/Hello_world/Text?oldid=423581#Kite','retina.anatomy.upenn.edu/~rob/ncman2.html','userpages.cs.umbc.edu/ypeng/Publications/1998/agile98-ciimplex.pdf#page=4','en.wikipedia.org/w/index.php?title=Oriel_(scripting_language)&oldid=1174897298','www.dcc.fc.up.pt/~ricroc/aulas/0910/il/apontamentos/wam.pdf#page=77','en.wikipedia.org/w/index.php?title=Yahoo_Query_Language&oldid=1276515340']
def query(data,cols='a,b',pick='b'):
 return f"select {pick} from csv where url='data:text/csv,{quote(data)}' and columns='{cols}'"
def ask(a,b):
 return f'(ask-one :sender {a} :receiver {b} :language KIF :content (fact 2 ?value))'
def tell(a,b,n,t):
 return f'(tell :sender {a} :receiver {b} :language KIF :content (fact {n} "{t}"))'
mb='MessageBox(OK, 1, INFORMATION, name$, "Title", reply)'
tests={
'atlas05':[('begin;integer i;i=60+5;printsymbol(i);endofprogram','A'),('begin;captionX;space;printsymbol(3*30);newline;endofprogram','X Z\n')],
'kite05':[('n = "41"|int + 2; n|print;','43'),('a = "15 11"|split(" "); b = (a[0])|int + (a[1])|int; b|print;','26')],
'neuronc05':[('v=5; printf("%d",v*7);','35'),('s="cat"; s+="s"; printf("%s!",s);','cats!')],
'kqml05':[(tell('a','b',1,'x')+tell('a','b',2,'y')+ask('b','a'),'y'),(tell('a','c',2,'p')+tell('b','c',2,'q')+ask('c','b'),'q')],
'oriel05':[('UseCaption("A")\nWinGetActive(name$)\nUseCaption("B")\n'+mb,'A'),('UseCaption("Alpha")\nWinGetActive(name$)\nWinShow(name$, MAXIMIZE, ok)\n'+mb+'\n'+mb,'AlphaAlpha')],
'wam05':[('put_variable X1,A1\nget_variable X2,A1\nget_constant abc,X2\nproceed','abc'),("put_variable X1,A1\nput_constant 'z',A2\nget_value X1,A2\nproceed",'z')],
'yql05':[(query("1,A\n2,B"),'A\nB'),(query('1,"x,y"'),'x,y'),(query('4,2',pick='a'),'4')]}
def register(reg):
 for k,ref in zip(labels,refs):
  reg(k,'python',['-B','/tools/spr52005a/execute.py',k],tests[k]+[(wrap[k]('e;fg\nxyz\n'),'e;fg\nxyz\n')],ref)

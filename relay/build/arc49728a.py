import json
D='__INSERT_TABLE__'
class Program(str):pass
def encode(s,n):
 f={'backstart28':'o {}\n','linguine28':'0={},0$,',}[n]
 return s.translate({i:f.format(i) for i in range(128)})
def numeric(s,n,start='',end=''):
 assert s.isascii() and '\0' not in s
 y=Program(start+D.join(encode(t,n) for t in s.split(D))+end)
 y.original=s
 return y
def back(s):return numeric(s,'backstart28')
def ling(s):
 assert s.endswith('\n')
 return numeric(s[:-1],'linguine28','1[','0=10,0$]0\n')
def qcl(s):
 assert s.endswith('\n') and '"' not in s
 return ''.join('print "'+t+'";\n' for t in s[:-1].split('\n'))
def app(t):
 return 'package { import loom.Application; public class Main extends Application { override public function run():void { '+t+' } } }\n'
def loom(s):
 if type(s)==Program:
  text=json.dumps(s.original)[1:-1].replace('\\"',r'\u0022').replace("'",r'\u0027')
  return app("var data:String = '"+text+"'; for (var i:int=0; i<data.length; i++) { trace('o ' + data.charCodeAt(i) + ''); }")
 assert s.endswith('\n')
 return app('trace('+json.dumps(s[:-1])+');')
def service(body):return '(define-service (render) '+body+')\n'
def hop(s):
 if type(s)==Program:
  return service('(string-append "1[" (apply string-append (map (lambda (c) (string-append "0=" (number->string (char->integer c)) ",0$,")) (string->list '+json.dumps(s.original)+'))) "0=10,0$]0\\n")')
 return service(json.dumps(s))
def transcript(x):return 'Greeting usingPlatform: platform = (\n platform Transcript open show: '+x+'.\n)\n'
def news(s):return transcript("'"+s.replace("'","''")+"'")
wrap=dict(loom28=loom,qcl28=qcl,backstart28=back,hop28=hop,linguine28=ling,newspeak28=news)
labels={k:[n,t+' subset / CPython WASI'] for k,n,t in zip(wrap,['LoomScript','QCL','BackStart','Hop','Linguine','Newspeak'],['Application trace and indexed strings','Basis gates, measurement and print','Counter machine','Pure Scheme string services','Indexed cells and branches','Transcript and binary sends'])}
bad=dict(loom28=app('trace(z);'),qcl28='qureg q[1]; Not(q[1]);',backstart28='i 2\nd 3',hop28=service('(missing 1)'),linguine28='1[0=2]4',newspeak28=transcript("'ok' + 2"))
def register(reg):
 def r(n,url,tests):reg(n,'python',['-B','/tools/arc49728a.py',n],tests,url)
 r('loom28','pldb.io/concepts/loomscript.html',[(app('var n:Number = 7; trace(n + 5);'),'12\n'),(app('var text:String = "Q"; trace(text.charCodeAt(0));'),'81\n'),(app('var a:String = "AZ"; for (var j:int=0; j<a.length; j++) { trace("[" + a.charCodeAt(j) + "]"); }'),'[65]\n[90]\n')])
 r('qcl28','www.itp.tuwien.ac.at/~oemer/doc/qcldoc.pdf',[('qureg a[3]; int n; Not(a[2]); measure a,n; print n;','4\n'),('qureg r[2]; int v; Not(r); Not(r[0]); measure r,v; print v+3;','5\n'),('int j=4; print j*3; print "ok";','12\nok\n')])
 r('backstart28','esolangs.org/w/index.php?title=BackStart&oldid=105001',[('i 69\nd 4\no 0','A'),('i 50\no 0\ni 1\no 0','23'),('o 98\no 33','b!')])
 r('hop28','pldb.io/concepts/hop.html',[(service('(let ((x "Hi")) (string-append x x))'),'HiHi'),(service('(number->string (+ 14 7))'),'21'),(service('(apply string-append (map (lambda (k) (number->string (char->integer k))) (string->list "AC")))'),'6567')])
 r('linguine28','esolangs.org/w/index.php?title=Linguine&oldid=115790',[('1[0=65,0$,0+1,0$]0','AB'),('1[2=7,-1=20,-1-*2,-1#]0','13'),('1[1+1,1#,1<3:1]0','123')])
 r('newspeak28','pldb.io/concepts/newspeak.html',[(transcript('2 + 4 * 5'),'30'),(transcript("'Carol''s' size"),'7'),(transcript("'a' , 'b'"),'ab')])

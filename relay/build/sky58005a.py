D='__INSERT_TABLE__'
class Frame(str):pass
alpha='0123456789abcdefX'
chars=alpha+''.join(chr(i) for i in range(128) if chr(i) not in alpha)
positions=sorted(((i,j) for i in range(-8,9) for j in range(-8,9)),key=lambda p:abs(p[0])+abs(p[1]))
paths={ord(c):'>'*x+'<'*(-x)+'v'*y+'^'*(-y) for c,(x,y) in zip(chars,positions)}
def inverse(x):return x[::-1].translate(str.maketrans('<>^v','><v^'))
def record(i):return paths[i]+'~'+inverse(paths[i])+';'
def table(d,name):return d.translate({i:record(i) for i in range(128)})
def acron(s):
 assert s.isascii()
 ids=sorted(set(map(ord,s.replace(D,'')+alpha)))
 head='{{>>}'+''.join('{{'+paths[i]+'{'+('~'*i)+'{{'+inverse(paths[i])+'{' for i in ids)+'{<v{'
 result=Frame(head+D.join(table(y,None) for y in s.split(D)))
 result.head=head;result.raw=s;result.ids=ids
 return result
def banana(s):
 assert '\n' not in s.raw
 return 'V'+s.raw+'\nXprint('+repr(s.head)+'+var[0][:-1].translate('+repr({i:record(i) for i in s.ids})+"),end='')\nS\n"
wrap=dict(banana05=banana,acron05=acron)
labels={'banana05':['Banana Golf','Line-based variable list, arithmetic and restricted X print expressions / CPython WASI'],'acron05':['ACRONYM','Three wraparound layers, targeters and command-cell transfers / CPython WASI']}
tests={'banana05':[('A6,7,3,1\nS','42\n'),('Vblue\nW0\nS','blue\n\n'),('H\nS\nB','Hello, World!\n')],
'acron05':[('{{>>}'+'~'*84+'{v<{~','T'),('{{<}'+'~'*65+'{<v{~~','AA'),('{{<}'+'~'*60+'{<v{~','<')]}
refs=['github.com/Hippopotomonstrosesquipedalian/Banana-Golf/blob/d52fa1ff494b6dd3aef46799fc47e14612c547eb/bananagolf.py','esolangs.org/w/index.php?title=ACRONYM&oldid=32430']
def register(reg):
 for k,ref in zip(labels,refs):reg(k,'python',['-B','/tools/sky58005a/execute.py',k],tests[k],ref)
def bpml(s):
 from html import escape
 text=escape(s).replace('\\','&#92;').replace('\n','&#10;')
 return "<process name='Delivery'><sequence><assign to='Part'>"+text+"</assign><operation name='Publish'><participant name='Receiver'/><output message='Publication'><assign to='Body' from='Part/text()'/></output><input message='Ack'/></operation></sequence></process>"
def tele(s):
 assert not set(s)&set('"\\\n')
 return 'Report: class = ( public see getReport ); getReport: op () String = { if 2 * 3 == 6 { "'+s+'" } else { "" } };'
def estelle(s):
 assert '\n' not in s
 return "body Producer for Sender; state Ready, Sent; initialize to Ready begin end; trans from Ready to Sent begin output wire.text('"+s.replace("'","''")+"') end; end;"
wrap.update(estelle05=estelle,tele05=tele,bpml05=bpml)
labels.update(estelle05=['Estelle','Finite state module bodies and output interactions / CPython WASI'],tele05=['Telescript','Public class operations, typed results, arithmetic and guarded expressions / CPython WASI'],bpml05=['BPML','Sterling sequence, process-data assignments, XPath references and message output / CPython WASI'])
tests.update(estelle05=[
(estelle("It's here"),"It's here"),
(estelle('A').replace("wire.text('A')","wire.text('A'); output wire.text('B')"),'AB'),
(estelle('Wait').replace('initialize to Ready','initialize to Sent'),'')],
tele05=[
('Box: class = ( public see get ); get: op () Integer = { 4 + 5 * 2 };','14'),
(tele('a').replace('2 * 3','2 * 4'),''),
(tele('accepted').replace('2 * 3 == 6','7 - 4 != 8'),'accepted')],
bpml05=[
(bpml('<>&"'),'<>&"'),
(bpml('hello').replace("from='Part/text()'","from='concat(Part/text(),Part/text())'"),'hellohello'),
(bpml('abc').replace("from='Part/text()'","from='string-length(Part/text())'"),'3')])
refs.extend(['www.sba.org.br/revista/vol12/v12a274.pdf#page=15','www.slideshare.net/slideshow/telescript-white-paper-3/56387441','www.ibm.com/docs/en/b2b-integrator/6.2.2?topic=data-different-types-assigns'])

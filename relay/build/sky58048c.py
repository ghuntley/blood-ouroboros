import json
D='__INSERT_TABLE__'
class AH(str):pass
def cmd(*ns):return ''.join('a'*i+'h' for i in ns)
def enc(s):return s.translate({ord(c):cmd(ord(c)) for c in set(s)})
def emit(s):
 assert s.isascii() and chr(0) not in s
 v=AH(cmd(8)+D.join(map(enc,s.split(D)))+cmd(0,13,7))
 v.raw=s
 return v
def prog(data,action,prefix='',suffix='',name='Put',value='c'):
 return ('using System; using Microsoft.Singularity.Channels; public class Worker { '
  'public contract Pipe { in message '+name+'(int x); out message Ack(); state Start: '+name+'? -> Ack! -> Start; } '
  'public static void Main() { Pipe.Imp! w; Pipe.Exp! r; Pipe.NewChannel(out w, out r); '
  'Console.Write('+json.dumps(prefix)+'); foreach (char c in '+json.dumps(data)+') { '
  'w.Send'+name+'('+value+'); int n; r.Recv'+name+'(out n); r.SendAck(); w.RecvAck(); '
  +action+' } Console.Write('+json.dumps(suffix)+'); delete r; delete w; } }\n')
def producer(s):return prog(s.raw,"Console.Write(new string('a', n)); Console.Write(\"h\");",cmd(8),cmd(0,13,7))
wrap={'ahh48':emit,'sing58048':producer}
labels={'ahh48':['Ahhlang','Unary accumulator and two-stack machine / C WASI'],'sing58048':['Sing Sharp','Typed channel contracts, ordered messages and foreach / CPython WASI']}
st=[(prog('ab','Console.Write(n*2);',name='Num',value='c-96'),'24'),(prog('x',"Console.Write(new string('!', n));",'hi',value='3'),'hi!!!'),(prog('CD','Console.Write(n+1);','<','>','Value'),'<6869>')]
at=[(cmd(1,65,2,3,1,66,2,4,7),'AB'),(cmd(8,65,66,0,6,5,2,7),'B'),(cmd(8,72,105,0,13,7),'Hi')]
negative={'ahh48':cmd(8,65),'sing58048':st[0][0].replace('RecvNum','RecvAck')}
def register(reg):
 reg('sing58048','python',['-B','/tools/sing58048.py'],st,'github.com/lastweek/source-singularity/blob/d37047d36f26f7543224905ae35a369448be904e/base/Applications/Tests/ChannelDemo/ChannelDemo.sg')
 reg('ahh48','sky58048c',['ahh48'],at,'esolangs.org/w/index.php?title=Ahhlang&oldid=192440')

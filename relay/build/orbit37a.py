"""Middle Manager constructs 14 source by indexing a local table of stack expressions."""
import json
D='__INSERT_TABLE__'
CODES=(':o', '1o', '::1:>--o', '1:4>1-o', '4o', '1-:4-o', '1-4-o', '11::-4-o', '1-:1-o', '1-1-o', '1:1--o', '11o', '1::4<---o', '1:4--o', '14o', '::1:4>--o', '1-::-1-4-o', '14::1<4--o', '14::-:4--o', '1-::-1-1-o', '::1:1>-1-o', '1:1:>--o', '::11:>--o', '1:1>4-:4-o', '1:1>:4--o', '::1:1>4--o', '1:1>4-4-o', '1:4:>--o', '4-::4<--o', '1:1>4-1-o', '1:41>11-o', '1:4>1-1o', '4-:4-o', '1:44>11-o', '1:4>1-4o', '4-:1-o', '4-4-o', '4:1--o', '1::-4:1--o', '4-1-o', '4:4--o', '41o', '1::-:41--o', '44::-1-o', '44o', '::4:1>--o', '1-:4--4-o', '1-:1>44-o', '::4:4>--o', '1-:4--1-o', '1-4:4-o', '1-:4-1o', '1-:4:1<--o', '1-4:1-o', '1-:4-4o', '1-:44-o', '1-44-o', '1-::41<--o', '1-:41-o', '1-41-o', '::1:>-41-o', '1-4-1o', '1-:4:1->1-o', '1-41::-4--o', '1-4-4o', '11-1-::-44-o', '4::-11-4-o', '111::-44-o', '1-1::4<--o', '4::-11-1-o', '111::-41-o', '11::-4-1o', '1-::1-:1--o', '114::-41-o', '11::-4-4o', '1-::1<-4-o', '1-:1--4-o', '1-1:4-o', '4:1:>--o', '1-:1--1-o', '1-1:1-o', '1-:1-1o', '1-1-:1--o', '1-:4>11-o', '1-:1-4o', '1-:14-o', '1-14-o', '11-::1<--o', '1-:11-o', '1-11-o', '1:1:<-1--o', '1-1-1o', '11::4<---o', '1:1:<-4--o', '1-1-4o', '11-:4-o', '1:1-4-o', '1:11>4-o', '11-:1-o', '1:1-1-o', '11:1--o', '1:1--1o', '1:1:4<---o', '11:4--o', '1:1--4o', '11-1-::-4-o', '11-4-o', '111::-4-o', '14-::4<--o', '11-1-o', '1:11--o', '111o', '1::14<---o', '1:14--o', '114o', '::1:14>--o', '1:4-:1-o', '1:4:<-1--o', '1:4--:1--o', '1::4<--1-o', '1:4:<-4--o', '1:1:1>--o', '14-:4-o', '1::4-:<-4-o', '1:1:4>--o', '14-:1-o', '1:4-4-o', '14:1--o')
class Program(str):pass
def encode(d):
    assert d.isascii()
    return ''.join(CODES[ord(ch)] for ch in d)
def fourteen(s):
    p=Program(D.join(map(encode,s.split(D))))
    p.target=s
    return p
def middle(s):
    if not isinstance(s,Program):
        return 'deliverable core_objective(){ stakeholder_update("%s",'+json.dumps(s)+'); deliver 0; }\n'
    assert '\0' not in s.target
    return ('deliverable core_objective(){touchpoint *t[128]={'+','.join(map(json.dumps,CODES))+'};'
            'touchpoint *s='+json.dumps(s.target)+';deliverable i=0;circle_back(s[i]){'
            'stakeholder_update("%s",t[s[i]]);i++;}deliver 0;}\n')
wrap={'middlemanager':middle,'langfourteen':fourteen}
labels={'middlemanager':['Middle Manager','Local .mm parser and interpreter / CPython WASI'],'langfourteen':['14','Local integer stack and rotating queue interpreter / CPython WASI']}
def register(reg):
    reg('middlemanager','python',['-B','/tools/orbit37a/mm.py'],[
      ('deliverable core_objective(){deliverable x=1;scale_across(deliverable n=2;n<=6;n++){x*=n;}stakeholder_update("%d",x);deliver 0;}','720'),
      ('deliverable core_objective(){deliverable x=3;circle_back(x>0){lets_explore(x==2){stakeholder_update("!");}pivot_to{stakeholder_update("%d",x);}x--;}deliver 0;}','3!1'),
      ('deliverable core_objective(){touchpoint *s="abc";stakeholder_update("%c:%d",s[1],6*7);deliver 0;}','b:42'),
      (middle('hello "there"\n'),'hello "there"\n')],
      'esolangs.org/w/index.php?title=Middle_Manager&oldid=187385')
    reg('langfourteen','python',['-B','/tools/orbit37a/fourteen.py'],[
      ('14:4-O','-130'),
      ('4::->OO','40'),
      ('4(/:O::-1-)\\u','4321'),
      ('::-/14O\\u1O','1'),
      ('::-1:>1<-o','\n'),
      (fourteen('Hello ASCII!\n'),'Hello ASCII!\n')],
      'esolangs.org/w/index.php?title=14&oldid=202217')

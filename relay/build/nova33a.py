"""CLooP emits a postfix Calcutape expression for every ASCII code."""
import json
D='__INSERT_TABLE__'
def make():
    table=[]
    for n in range(128):
        if n<10:best=str(n)
        else:
            choices=[table[i]+table[n-i]+'+' for i in range(1,n//2+1)]
            choices.extend(table[i]+table[n//i]+'*' for i in range(2,10) if n%i==0)
            if n%2==0:choices.append(table[n//2]+'_+')
            choices.extend(table[i]+'_*' for i in range(2,12) if i*i==n)
            best=min(choices,key=len)
        table.append(best)
    return tuple(t+'@' for t in table)
programs=make()
translation=dict(enumerate(programs))
def emit(c):return programs[ord(c)]
class Tape(str):pass
def calcutape(s):
    assert s.isascii() and '\0' not in s
    out=Tape(D.join(z.translate(translation) for z in s.split(D)))
    out.target=s
    return out
def cloop(t):
    head='#bound 1;int main(int[][] args){'
    if isinstance(t,Tape):
        lookup=','.join(json.dumps(v) for v in programs)
        body='int[][] enc={'+lookup+'};int[] msg='+json.dumps(t.target)+';foreach(int i:0..msg#){io.put.str(enc[msg[i]]);}'
    else:body='io.put.str('+json.dumps(t)+');'
    return head+body+'return 0;}\n'
wrap={'cloop':cloop,'calcutape':calcutape}
labels={'cloop':['CLooP','Local bounded CLooP array, iteration and I/O interpreter / CPython WASI'],'calcutape':['Calcutape','Local postfix stack machine / CPython WASI']}
tests={
 'cloop':[
 ('#bound 8;int main(int[][] args){int n=1;for(infinity){n=n*2;}io.put.decimal(n);return 0;}','256'),
 ('#bound 1;int main(int[][] args){int[] a={66,67,68};foreach(int j:0..a#){io.put.char(a[j]-1);}return 0;}','ABC'),
 ('#bound 5;int main(int[][] args){int s=0;foreach(int i:1..4){s=s+i*i;}io.put.decimal(s);io.put.nl();return 0;}','30\n'),
 ('#bound 2;int main(int[][] args){int[][] z={"a","b"};io.put.strnl(z[1]);io.put.decimal(#z);return 0;}','b\n2')],
 'calcutape':[
 ('(square)52*_*4+@52*_*5+@','hi'),
 ('12+3*_%2*%','918'),
 ('5#1234567890%%','09'),
 ('34|%%?9%','34'),
 ('[ignored 99999}67*%','42')]}
def register(reg):
    for k,n,rev in [('cloop','CLooP',75018),('calcutape','Calcutape',93270)]:
        reg(k,'python',['-B','/tools/nova33a/'+k+'.py'],tests[k],f'esolangs.org/w/index.php?title={n}&oldid={rev}')

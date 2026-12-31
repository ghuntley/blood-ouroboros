D='__INSERT_TABLE__'
def table(s):return ','.join(map(str,map(ord,s)))
class Code(str):pass
def encode(s):
    assert s and not chr(0) in s
    p=Code('out '+(','+D+',').join(table(part) for part in s.split(D))+'\n');p.payload=s;return p
wrap={'apsw':encode}
labels={'apsw':['Apsw','Reversible bit memory, structured jumps and character output / CPython WASI']}
controls=[('set 0\nswap 0,2\nbase 2\nloop 0\nout 80\nendloop','P'),('set 1\nloop 0\nout 69\nendloop\nout 65,66','AB'),(encode('!"#$\n'),'!"#$\n')]
negative='loop 1\nout 23'
def register(reg):reg('apsw','python',['-B','/tools/spire48634b/run.py'],controls,'esolangs.org/w/index.php?title=Apsw&oldid=95067')

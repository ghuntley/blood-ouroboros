def emit(s):
 return s.translate({i:'w'+chr(i).upper() for i in range(97,123)})+'p'
controls=[('uqm41','42'),('uumYp','AA'),('dqmABC','BC'),(emit('Hello!'),'Hello!')]
negative='w'
labels={'letterspp14':['Letters++','Independent subset interpreter / CPython WASI']}
wrap={'letterspp14':emit}
def register(reg):reg('letterspp14','python',['-B','/tools/arc49714e/main.py'],controls,'esolangs.org/w/index.php?title=Letters%2B%2B&oldid=74124')

import spire48634b as apsw,spire48634a as oisc
D='__INSERT_TABLE__'
def bridge(s):
 l,r=s.split(D)
 # Apsw emits an ASCII decimal list. Reconstruct that list with the
 # OISC coprocessor, keeping its data declarations compact.
 p=l.rindex('wOwUwT ')+7
 q=r.index('<br>p')
 src=bytes(map(int,l[p:-1].split(','))).decode('ascii')+D+bytes(map(int,r[1:q].split(','))).decode('ascii')
 assert apsw.encode(src)[4:-1]==l[p:]+D+r[:q]
 l,r=l[:p],r[q:]
 def data(t):
    import re
    return ' '.join(str(ord(x)) if x in ('"',"'","#",'\n','\r','\t') else "'"+x+"'" for x in re.split("""(["'#\n\r\t])""",t) if x)
 return oisc.prog("""/jump begin
% data: """+data(src)+""" 0
% pos: data
% inc: -1
% num: -2
% sep: 44
% a: """+data(l)+""" 0
% q: a
% z: """+data(r)+""" 0
% endp: z
begin: /push *q
/exec inc
/sub inc q
/jump *q show
/jump begin
show: /push *pos
/exec num
/sub inc pos
/jump *pos done
/push sep
/exec inc
/jump show
done: /push *endp
/exec inc
/sub inc endp
/jump *endp end
/jump done
end: /halt""")

from collections import Counter
import string,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Source(str):pass
def convert(s,op,before='',after=''):
    m={ord(c):op(c) for c in set(s.replace(D,''))}
    out=Source(before+D.join(x.translate(m) for x in s.split(D))+after)
    out.raw=s
    return out
def compress(s,op):
    chars=list(dict(Counter(s.replace(D,'')+A).most_common()))
    avoid=A+''.join(map(op,chars))
    pool=''.join(c for c in string.ascii_letters+'_' if c not in avoid)
    keys=list(pool[:-9])+[a+b for a in pool[-9:] for b in pool[:-9]]
    m=dict(zip(chars,keys))
    return convert(s,m.__getitem__),[(c,m[c]) for c in A]+[(m[c],op(c)) for c in sorted(chars,key=lambda c:-len(m[c]))]
import atlas26c
def code(c):
    assert 0<ord(c)<128
    return ''.join('0'*int(i)+'1' for i in '%03d'%ord(c))
head='010101'
tail='0'*10+'1'
cells=['01011','10101','00110','10101','01010']
center=(2,2)
def route(bits,start=center,end=center):
    paths={start:''}
    for b in bits:
        new={}
        for (y,x),path in paths.items():
            for dy,dx,k in [(-1,0,'^'),(1,0,'v'),(0,1,'>'),(0,-1,'<'),(-1,1,'+'),(1,1,'-'),(1,-1,'*'),(-1,-1,'/')]:
                i,j=y+dy,x+dx
                if 0<=i<5 and 0<=j<5 and cells[i][j]==b:new.setdefault((i,j),path+k)
        paths=new
    return paths[end]
path={chr(i):route(code(chr(i))) for i in range(1,128)}.__getitem__
first=route(head[1:],(4,0))
last=route(tail,center,(0,4))+'\n'+'\n'.join(' '.join(row) for row in cells)
def irma(s):return convert(s,code,head,tail)
def corner(s):return convert(s.raw,path,first,last)
def table(d,k):return convert(d,path if k=='corner56017' else code)
def qmake(s):
    body,rules=compress(s.raw,path)
    return 'msg = "'+body+'"\n'+''.join('msg = $$replace(msg,"'+a+'","'+b+'")\n' for a,b in rules)+'log("'+first+'$$'+'{msg}'+last.translate(atlas26c.table)+'")\n'
labels={'corner56017':['To The Top Right Corner','Grid walk / C WASI']}
wrap={'corner56017':corner}
g='\na b c d e\nf g h i j\nk l m n o\np q r s t\nu v w x y'
controls=[('++++'+g,'uqmie'),('>>>>^^^^'+g,'uvwxytoje'),('^^^^>>>>'+g,'upkfabcde')]
bad=['^^'+g,'<'+g]
def register(reg):
    def prior(k,v,args,t,r):
        if k=='qmake':reg(k,v,['-B','/tools/sun56017a/qmake.py'],t+[('A = near\nlog($$replace(A,"e","o"))','noar')],r)
    atlas26c.register(prior)
    reg('corner56017','sun56017a',[],controls,'esolangs.org/w/index.php?title=To_The_Top_Right_Corner&oldid=140636')

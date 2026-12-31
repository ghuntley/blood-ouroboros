import re
D='__INSERT_TABLE__'
class Frame(str):pass
class EqChain(Frame):
    def replace(self,key,val,*args):
        z=super().replace(key,val,*args)
        if key==D:z+=')'*val.count('((+ @ ')
        return z
def ueck(s):
    a,b=s.split(D) if D in s else (s,'')
    def chunk(x):return x.translate({n:'((+ @ '+str(n)+') = ' for n in range(128)})
    z=EqChain('((+ @ /) = '+chunk(a)+ (D+chunk(b) if D in s else '')+'0'+')'*(len(a)+len(b)+1))
    z.raw=s
    return z
def echo(z):
    s=z.raw
    assert s.isascii()
    src=' '.join(str(ord(x)) if x in ('"', '\n','\r') else '"'+x+'"' for x in re.findall(r'["\r\n]|[^"\r\n]+',s))
    def show(x):return ' '.join(str(ord(c))+' say' for c in x)
    return (src+' reverse var(ch) var(n) 1 set(n) '+show('((+ @ /) = ')+' label(loop) set(ch) get(ch) 0 less goif(end) '+show('((+ @ ')+' get(ch) shout '+show(') = ')+' get(n) 1 add set(n) goto(loop) label(end) 48 say label(close) 41 say get(n) 1 subtract set(n) get(n) 0 greater goif(close)\n')
def spite(s):
    assert s and not s.endswith(D)
    z=Frame(D.join(''.join('$b,$P%'+c for c in p) for p in s[:-1].split(D))+'$P%'+s[-1])
    z.raw=s
    return z
def stack(z):
    import orbit55b
    t=orbit55b.stackfest(z.raw[:-1]).split('reverse in st')[0]
    def push(s):return ''.join('push '+str(ord(c))+' into x\noutascii from x\n' for c in s)
    return t+'x = >>\nreverse in st\nwhile st != null:\n    '+push('$b,$P%').replace('\n','\n    ')+'outascii from st\n'+push('$P%'+z.raw[-1])+'end\n'
def table(d,n):return d.translate({i:'$b,$P%'+chr(i) for i in range(128)}) if n=='spite58' else d.translate({i:'((+ @ '+str(i)+') = ' for i in range(128)})
wrap={'ueck58':ueck}
prior={'echoirember':echo}
labels={'ueck58':['Ueck','Expressions, register table, arithmetic and output modes / WASI SDK 35']}
tests={'ueck58':[('(+ @ (6 * 7))','42'),('((2 @ 7) = (+ @ ((2 ! 1) + 3)))','10'),('((+ @ /) = (+ @ (130 / 2)))','A')]}
refs={'ueck58':129349}
def register(reg):
 register_stack(reg)
 for n in wrap:reg(n,'sky58010a',[n],tests[n],'esolangs.org/w/index.php?title='+labels[n][0]+'&oldid='+str(refs[n]))
def register_stack(reg):
 import orbit55b
 def als(k,v,args,t,r):
  more=[('a = >>\nb = >>\npush "ZY" into a\nwhile a != null:\n    push 91 into b\n    outascii from b\n    outascii from a\n    push 93 into b\n    outascii from b\nend','[Y][Z]')]
  reg(k,v,args[:-1]+['/tools/sky58010a/orbit55b.js'],t+more,r)
 orbit55b.register(als)

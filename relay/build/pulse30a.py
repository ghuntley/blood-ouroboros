D='__INSERT_TABLE__'
class Program(str):pass
def tagged(text,payload):
    p=Program(text);p.payload=payload;return p
def bp_encode(s):return ''.join('p%dlt'%ord(c) for c in s)
def bp(s):
    assert s.isascii() and '\x00' not in s
    return tagged(D.join(bp_encode(part) for part in s.split(D)),s)
def pl_encode(s):return ''.join('?'+c for c in s)
def pl(s):return tagged(D.join(pl_encode(part) for part in s.split(D))+'#',getattr(s,'payload',s))
def su_encode(s):return ''.join(':%d\n'%ord(c) for c in s)
alpha='?p0123456789lt#'
header=''.join('+%d+%d\n'%(ord(c),ord(c)) for c in alpha)
def su(s):
    assert not set(s.replace(D,''))-set(alpha)
    return tagged(header+D.join(su_encode(part) for part in s.split(D)),getattr(s,'payload',s))
def table(s,k):
    s=bp_encode(s)
    if k=='backpackr':return s
    s=pl_encode(s)
    if k=='plts':return s
    return su_encode(s)
def jsi(s):
    if not isinstance(s,Program):
        assert '"' not in s and '\n' not in s
        return 'define instructions.js\nprint "'+s+'"\n'
    text=s.payload
    assert text.isascii()
    marks=iter(c for c in '|~@%!?{}^;:<>=' if c not in text)
    undo=[]
    for c in '"\n\r':
        if c in text:
            m=next(marks);text=text.replace(c,m);undo.append((ord(m),ord(c)))
    lines=['define instructions.js','set source "x'+text+'"','len end source','set i 1']
    labels={}
    def label(n):labels[n]=len(lines)+1
    def direct(s):
        for part in s.splitlines():lines.append('println '+part)
    direct(header)
    label('outer')
    lines+=['if_equal i end @finish','code n source i']
    for m,c in undo:
        lines+=['if_is n %d %d'%(m,len(lines)+3),'goto %d'%(len(lines)+4),'set n %d'%c]
    direct(su_encode(pl_encode('p')))
    lines+=['len digits n','set j 0']
    label('inner')
    lines+=['code d n j','println :63','print :','outln d','inc j','if_equal j digits @tail','goto @inner']
    label('tail')
    direct(su_encode(pl_encode('lt')))
    lines+=['inc i','goto @outer']
    label('finish')
    direct(su_encode('#'))
    return '\n'.join((line if i==1 else ' '.join(str(labels[t[1:]]) if t.startswith('@') else t for t in line.split(' '))) for i,line in enumerate(lines))+'\n'
wrap={'jsinstruction':jsi,'sucks':su,'plts':pl,'backpackr':bp}
labels={'jsinstruction':['JSInstruction','QuickJS instruction loader and general-purpose instruction library'],'sucks':['Sucks','Indirect register interpreter / CPython WASI'],'plts':['Plts','Two-ended character stack / CPython WASI'],'backpackr':['Backpackr','Two-dimensional stack terrain and bag / CPython WASI']}
jcontrols=[('set a 6\nset b 7\nmul n a b\nout n','42'),('set s "hello world"\nlen n s\nset i 1\ncode c s i\nout n\nprint :\nout c','11:101'),('set n 1\nout n\ninc n\nif_is n 4 7\ngoto 3\nstop','123'),('set a 12\nset b 5\nadd n a b\noutln n','17\n')]
bcontrols=[('p65ldplthp66lt','AB'),('p40p2lclp0lt','42'),('p67lp66lp65le','ABC'),('p66p1lrltp66lt','AB'),('p65u p90lt\nlt','A'),('v2\np65lt\np66lt','B'),(bp('ok!\n'),'ok!\n')]
pcontrols=[('?b%a?c#@','abccba'),('?a?b?c<>&','b'),('?x%y&$','xy'),(pl('?#@!'),'?#@!')]
scontrols=[('INC 0 40\nINC 1 2\nINC 0 *1\nOUT 0','42'),('+1+65\n:1\n+1+1\n:1','AB'),('INC 1 3\nINC 0 1\nOUT 0\nJEQ 0 1 5\nJEQ 0 0 1\nCLR 0\nOUT 0','1230'),('+2+1\n+*2+65\n:*2','A')]
def register(reg):
    reg('jsinstruction','qjs',['--std','--script','/tools/pulse30a/run.js'],[('define instructions.js\n'+x,y) for x,y in jcontrols],'esolangs.org/w/index.php?title=JSInstruction&oldid=135197')
    reg('sucks','python',['-B','/tools/pulse30a/sucks.py'],scontrols,'esolangs.org/w/index.php?title=Sucks&oldid=144823')
    for name,tests,ref in [('plts',pcontrols,'Plts&oldid=85194'),('backpackr',bcontrols,'Backpackr&oldid=116053')]:
        reg(name,'python',['-B','/tools/pulse30a/stack.py',name],tests,'esolangs.org/w/index.php?title='+ref)

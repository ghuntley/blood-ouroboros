import string,re
from collections import Counter
from ivy50617g import symbols as sad
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
key=dict(zip(alpha,string.ascii_uppercase))
def esc(s):return s.replace('\\','\\\\').replace('"','\\q').replace('\n','\\n')
def deja(s):return '!print\\ "'+esc(s)+'"'
def yeo(s):return 'H1'+D.join(x.encode().hex() for x in s.split(D))
def limp(s):
    assert not set('<>\n() ') & set(s)
    return 'Alice<'+s+'>'
def nums(s):return ''.join(str(x)+',' for x in s.encode())
def soko(s):
    a,b=s.split(D)
    assert b
    return '######\n###*##\n#@H**#\n###B##\n######\n---\n@:23,10\nh:'+nums(a)+D+nums(b)[:-1]+'\n---\nrwrwpu'
def command(c,k):
    t='!'+sad[c]
    if k=='deja17':return t
    t=t.encode().hex()
    if k in ('yeo17','limp17'):return t
    if k=='soko17':return nums(t)
    if k=='swap17':return key[c]+' '
    if k=='ptr17':return write(key[c]+' ')
    if k=='sig17':return 'emit '+key[c]+'\n'
    raise KeyError(k)
def table(d,k):
    return d.translate({ord(c):command(c,k) for c in alpha})
def bits(c):return ' '.join('out'+v for v in format(ord(c),'08b')[::-1])
def swap(s):
    l,r=s.split(D)
    header,main=l.split('h:')
    main=''.join(chr(int(v)) for v in main[:-1].split(','))
    # One byte function per byte used by the map and numeric stack.
    pool=iter(string.ascii_lowercase+string.digits+string.ascii_uppercase[17:])
    chars=sorted(set(header+'h:'+r+nums('0123456789abcdef')))
    byte={c:next(pool) for c in chars}
    defs=[byte[c]+': '+bits(c) for c in chars]
    def emit(t):return ''.join(byte[c] for c in t)
    def define(k,v):defs.append(k+': '+' '.join(v))
    # Symbols stand for one hexadecimal digit of a counted byte string.
    enc={}
    for c in sorted(set(main)):
        enc[c]=next(pool,'f'+str(len(enc)))
        define(enc[c],emit(nums(c)))
    for c in alpha:define(key[c],emit(command(c,'soko17')))
    body=' '.join(enc[c] for c in main)
    # Share fixed 12-nibble groups across the payload.
    toks=body.split()
    for width in (8,4,2):
        groups=Counter(tuple(toks[i:i+width]) for i in range(0,len(toks),width))
        lut={g:'f'+str(len(defs)+j+50) for j,(g,n) in enumerate(groups.most_common(130)) if n>=4}
        for group,name in lut.items():define(name,group)
        new=[]
        for i in range(0,len(toks),width):
            g=tuple(toks[i:i+width])
            if g in lut:new.append(lut[g])
            else:new.extend(g)
        toks=new
    return '\n'.join(defs)+'\nmain: '+' '.join(emit(header+'h:'))+' '+' '.join(toks)+' '+D+' '.join(emit(r))+'\n'
def name(c):return chr(65+ord(c)%26)+str(ord(c)//26)
def write(s):return ''.join('out '+name(c)+';\n' for c in s)
def ptr(s):
    assert s.isascii() and chr(0) not in s
    return ''.join('new *'+name(chr(i))+';\n' for i in range(1,128))+D.join(write(x) for x in s.split(D))
def sig(s):
    # Constant listeners for individual statements and dictionary phrases.
    a,b=s.split(D)
    names={name(chr(i)):chr(i) for i in range(1,128)}
    first=a.index('out ')
    header=a[:first]
    def unpack(x):
        t=''.join(names[n] for n in re.findall(r'out (\w+);',x))
        assert write(t)==x
        return t
    left,right=unpack(a[first:]),unpack(b)
    defs=[];links=[]
    def add(k,values):
        defs.append('signal '+k+'\nlistener l'+k+' {\n'+''.join('emit '+v+'\n' for v in values)+'}')
        links.append('connect '+k+' and l'+k)
    def byte(t):
        for c in t:
            for bit in format(ord(c),'08b'):yield 'out_'+bit
    # Factor byte output through one listener per distinct byte.
    texts={k:command(c,'ptr17') for c,k in key.items()}
    texts.update({'q'+str(ord(c)):write(c) for c in sorted(set(left+right))})
    for x in sorted(set(header+''.join(texts.values()))):
        add('b'+str(ord(x)),byte(x))
    def stream(t):return ('b'+str(ord(x)) for x in t)
    for k,v in texts.items():add(k,stream(v))
    def expand(t):return ''.join('emit q'+str(ord(c))+'\n' for c in t)
    return '\n'.join(defs)+'\nlistener on_init {\n'+'\n'.join(links)+'\n'+''.join('emit '+v+'\n' for v in stream(header))+expand(left)+D+expand(right)+'}\n'
def nasl(s):
    l,r=s.split(D)
    def quoted(t):
        assert not set('@\\\"')&set(t)
        return '"'+t.replace('\n','@').replace('}','|')+'"'
    def raw(t):
        return 'raw_string('+','.join(map(str,t.replace('\n','@').encode()))+')'
    def replace(v,a,b):
        return v+'=str_replace(string:'+v+',find:'+raw(a)+',replace:'+raw(b)+');'
    # Compress recurrent listener invocations as single printable characters.
    header,body=l.split('listener on_init {\n',1)
    ix=body.index('emit q')
    head=header+'listener on_init {\n'+body[:ix]
    seq=re.findall(r'emit q(\d+)\n',body[ix:])
    assert ''.join('emit q'+c+'\n' for c in seq)==body[ix:]
    payload=''.join(chr(int(c)) for c in seq)
    keys=sorted(set(payload))
    def replaceLF(t):return 'str_replace(string:str_replace(string:'+t+',find:raw_string(124),replace:raw_string(125)),find:raw_string(64),replace:raw_string(10))'
    # Use distinct non-overlapping tokens for all input bytes.
    alphabet=''.join(c for c in string.ascii_letters+string.digits+'!#$%&()*+-./:;<=>?[]^_{|}~' if c not in 'emitq0123456789}')
    assert len(keys)<=len(alphabet)
    lut=dict(zip(keys,alphabet))
    # The listener definitions repeat many instruction and connection prefixes.
    helpers=''
    for token,word in zip('!#$%&()*+-./:;?^~',('emit out_0\n','emit out_1\n','emit b','listener l','signal ','connect ',' and l','004','101','119','117','110','32\n','59\n','10\n','97\n','111')):
        if token in head or head.count(word)*(len(word)-1)<90:continue
        head=head.replace(word,token)
        helpers=replace('h',token,word)+helpers
    v='h='+quoted(head)+';'+helpers
    # Factor repeated bounded phrases in the encoded main body. Each temporary
    # token is outside the encoded alphabet and is expanded before event names.
    stream=''.join(lut[c] for c in payload)
    pool=[c for c in string.ascii_letters+string.digits+'!#$%&()*+-./:;<=>?[]^_{|~' if c not in stream]
    freq=[]
    for width in (4,7,10,16):
        seq=Counter(stream[j:j+width] for j in range(0,len(stream)-width+1))
        freq.extend((n*(width-1),w) for w,n in seq.most_common(160) if n*(width-1)>150)
    helpers=''
    for _,word in sorted(freq,reverse=True):
        if not pool:break
        if stream.count(word)*(len(word)-1)<140:continue
        c=pool.pop()
        stream=stream.replace(word,c)
        helpers+=replace('p',c,word)
    v+='p='+quoted(stream)+';'+helpers
    for c in keys:v+=replace('p',lut[c],'emit q'+str(ord(c))+'\n')
    v+='d="'+D+'";'
    for i,c in enumerate(alpha):v+=replace('d',c,'~'+chr(103+i)+'~')
    for i,c in enumerate(alpha):v+=replace('d','~'+chr(103+i)+'~',command(c,'sig17'))
    return v+'display('+replaceLF('h+p+d+'+quoted(r))+');\n'
wrap={'sig17':sig,'ptr17':ptr,'swap17':swap,'soko17':soko,'limp17':limp,'yeo17':yeo,'deja17':deja}
labels={'sig17': ['Signals', 'Listener lists and byte-output signals / CPython WASI']}
controls=[('signal go\nlistener letter {\nemit out_0\nemit out_1\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_1\n}\nlistener on_init {\nconnect go and letter\nemit go\n}', 'A'), ('signal go\nlistener letter {\nemit out_0\nemit out_1\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_1\n}\nlistener on_init {\nconnect go and letter\nconnect go and letter\nemit go\nclear go\nemit go\n}', 'AA'), ('signal go\nlistener letter {\nemit out_0\nemit out_1\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_1\n}\nlistener on_init {\nconnect go and letter\ndisconnect go and letter\nemit go\nemit out_0\nemit out_1\nemit out_0\nemit out_1\nemit out_1\nemit out_0\nemit out_1\nemit out_0\n}', 'Z'), ('signal go\nlistener letter {\nemit out_0\nemit out_1\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_1\n}\nlistener on_init {\nemit halt\nemit out_0\nemit out_1\nemit out_1\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_1\n}', '')]
bad=['signal go\nlistener letter {\nemit out_0\nemit out_1\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_1\n}\nlistener on_init {\nemit missing\n}', 'signal go\nlistener letter {\nemit out_0\nemit out_1\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_0\nemit out_1\n}\nlistener on_init {\nemit out_0\n}']
def register(reg):
    reg('sig17',"python",["-B","/tools/spr52017a/main.py"],controls,'esolangs.org/w/index.php?title=Signals&oldid=155239')

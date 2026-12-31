import json,re,string
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def eso(s):
    assert s.endswith('\n')
    return 'msg = '+json.dumps(s[:-1])+'\nPRINT msg\nEND\n'
def cell(c):return ord(c)+10
def show(c):return '|'+str(cell(c))+'|'
def skull(s):
    chars=sorted(set(s.replace(D,alpha)))
    return ':ASC:'+''.join('{%d[+%d]}'%(cell(c),ord(c)) for c in chars)+D.join(''.join(map(show,x)) for x in s.split(D))
def calls(s):
    return s.translate({ord(c):'E'+c for c in alpha})
def confuse(s):
    def text(t):return ''.join('.'+c+'N' for c in t)
    l,r=s.split(D)
    defs=''.join('E)'+text(show(c))+'('+c for c in alpha)
    available=iter(c for c in string.ascii_letters+string.punctuation if c not in alpha+"z()")
    library={show(c):c for c in alpha}
    start=l.index('|')
    parts=re.findall(r'\|[0-9]+\|',l[start:]+r)
    for item in sorted(set(parts),key=lambda key:(-parts.count(key),key)):
        if item not in library:
            name=next(available,None)
            if name is None:break
            defs+='E)'+text(item)+'('+name
            library[item]=name
    def compact(x):
        return re.sub(r'\|[0-9]+\|',lambda m:'E'+library[m[0]] if m[0] in library else text(m[0]),x)
    return defs+'E)'+compact(r)+'(z'+text(l[:start])+compact(l[start:])+D+'EzF' 
def reflect(s):
    assert s.endswith(D+'EzF') and '\n' not in s
    head=s.split(D)[0]
    return 'v'+head+D+'P'*(len(head)+3)+'o'
def lit(s):
    b=s.encode();a=[]
    for i in range(0,len(b),3):
        q=b[i:i+3]
        a.append(chr(0xac00+(q[0]<<4)+(q[1]>>4 if len(q)>1 else 0)))
        if len(q)==3:a.append(chr(0xac00+((q[1]&15)<<8)+q[2]))
        elif len(q)==2:a.append(chr(0xbc00+(q[1]&15)))
    return ''.join(a)
def sclip(s):
    pref=s[1:].split(D)[0]
    assert reflect(pref+D+'EzF')==s
    return '丟標'+lit('v')+'標'+lit(pref)+'⓵'+D+lit('EzF')+'併梴'+lit('P')+'伸'+lit('\n>')+'⓶'+lit('o')+'併'
def encode(c):return lit('E'+c)+'⓵'
def table(d,k):
    if k=='skullivy':return d.translate({ord(c):show(c) for c in alpha})
    if k=='confusingivy':return calls(d)
    if k=='rflctivy':return calls(d)+'EzF\n>'+'PP'*len(d)
    if k=='scliptingivy':return d.translate({ord(c):encode(c) for c in alpha})
    return d
def nasl(s):
    def raw(t):return 'raw_string('+','.join(map(str,t.encode()))+')'
    a,b=s.split(D)
    v='s="'+D+'";'
    for c in alpha:v+='s=str_replace(string:s,find:"'+c+'",replace:'+raw(encode(c))+');'
    # Factor frequently repeated literal byte pairs into named binary strings.
    from collections import Counter
    data=list(map(str,a.encode()))
    for name in [x for x in string.ascii_letters if x!='s']+['v'+str(k) for k in range(96)]:
        counts=Counter(zip(data,data[1:]))
        if not counts:break
        def saved(pair):
            n,m=pair
            return counts[pair]*(len(n)+len(m)+1-len(name))-16-len(n)-len(m)-len(name)
        n,m=max(counts,key=saved)
        if saved((n,m))<=0:break
        v+=name+'=raw_string('+n+','+m+');'
        fresh=[];i=0
        while i<len(data):
            if data[i]==n and i+1<len(data) and data[i+1]==m:
                fresh.append(name);i+=2
            else:fresh.append(data[i]);i+=1
        data=fresh
    return v+'display(raw_string('+','.join(data)+'),s,'+raw(b)+');\n'
wrap={'naslivy':nasl,'scliptingivy':sclip,'rflctivy':reflect,'confusingivy':confuse,'skullivy':skull,'esopyivy':eso}
labels={'naslivy': ['NASL', 'Scalar expressions and byte strings / CPython WASI']}
controls=[('display(6*7);', '42'), ('a="input"; display(str_replace(string:a,find:"p",replace:"P"));', 'inPut'), ('display(raw_string(65,66),strlen("abc"));', 'AB3')]
bad=['display(unknown);', 'nope(1);']
def register(reg):
    reg('naslivy',"python",["-B","/tools/ivy50617a/main.py"],controls,'github.com/greenbone/openvas-scanner/blob/5970c5a330236b28f70c35da0a2590c7b59e723b/nasl/nasl_text_utils.c')

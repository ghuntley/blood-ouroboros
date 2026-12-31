import json,string
D='__INSERT_TABLE__'
chars='0123456789abcdefX'
def uni(s):
    left,right=s.split(D)
    alphabet=sorted(set(left+right+chars))
    names=iter(c for c in string.ascii_letters+string.digits+'!#$%&(),/;?^_~' if c not in chars)
    def make(c):
        v=c if c in chars else next(names)
        code=''
        for i in bin(ord(c))[2:]:
            if code:code+='+'+v+v+' '
            if i=='1':code+='+'+v+' '
        return v,code
    rows={c:make(c) for c in alphabet}
    o=''.join(z for _,z in rows.values())+D.join(''.join('@'+rows[c][0]+' ' for c in t) for t in (left,right))+'.'
    a,b=o.split(D);return ' '*(-len(a)%3)+a+D+b+' '*(-len(b)%3)
def pfd(s):
    def chunk(t):
        assert len(t)%3==0
        return ''.join('p'+t[i:i+3] for i in range(0,len(t),3))
    a,b=s.split(D)
    return chunk(' '*(-len(a)%3)+a)+D+chunk(b+' '*(-len(b)%3))+'.'
def pab(s):
    return D.join('Ȣ'.join(t)+'Ȣ' for t in s.split(D))
def table(d,n):
    if n=='unilot':return ''.join('@'+c+' ' for c in d)
    v=''.join('p@'+c+' ' for c in d)
    return v if n=='pfdeluxe' else 'Ȣ'.join(v)+'Ȣ'
def trans(s):
    a,b=s.split(D)
    assert '\n' not in s and '|' not in s
    return (' -> |'+D+'~\n'+''.join(c+' -> '+table(c,'pab')+'\n' for c in chars)+'~ -> '+b+'\n| -> '+a).replace('Ȣ',':')+'\n: -> Ȣ'
def xgcc(s):return 'LDS '+json.dumps(s)+' DBUG STOP'
def myrtle(t):return 'script Example {\nfunc main returns: int {\n'+t+'\n}\n}\n'
wrap={'unilot':uni,'pfdeluxe':pfd,'pab':pab,'trans13':trans,'xgcc':xgcc,'myrtle':lambda s:myrtle('print('+json.dumps(s)+')')}
labels={n:[l,'Independent '+desc+' / CPython WASI'] for n,l,desc in [
 ('unilot','Unilot','variable arithmetic and conditional subset'),
 ('pfdeluxe','Print Function Deluxe','accumulator and literal triples'),
 ('pab','Pab','arithmetic and Unicode output subset'),
 ('trans13','Translator','ordered nonrecursive replacements'),
 ('xgcc','XGCC','stack arithmetic and byte strings'),
 ('myrtle','MyrtleScript','main and integer repeat loops')]}
negative={
'unilot':('!','unknown command'),'pfdeluxe':('pab','short triple'),'pab':('☃','unsupported opcode'),
'trans13':('bad','expected arrow'),'xgcc':('ADD','stack underflow'),'myrtle':(myrtle('fail'),'bad statement')}
def register(reg):
    def add(n,tests,ref):
        reg(n,'python',['-B','/tools/arc49713a/'+n+'.py'],tests,ref)
    wiki='esolangs.org/w/index.php?title='
    add('unilot',[('+x +xx +xx +xx +xx +xx +xx +x @x .','A'),('+x +xx +xx +xx +x +x @x .','\n'),('>ab +aa +aa +aa +aa +aa @a .',' ')],wiki+'Unilot&oldid=91104')
    add('pfdeluxe',[('pabcpxyz','abcxyz'),('%00L*^p','42'),('&9+3-1^p','11')],wiki+'Print_Function_Deluxe&oldid=91395')
    add('pab',[('HȢiȢ','Hi'),('!ф Ȣ','A'),('Bđ ߁','34')],wiki+'Pab&oldid=170509')
    add('trans13',[(' -> 1\n1 -> 111','111'),(' -> abba\nb -> c\nac -> v','vca'),(' -> abc\nb -> ','ac')],wiki+'Translator&oldid=177996')
    add('xgcc',[('6 7 MUL DBUG','42'),('LDS "ABC" 2 GET DBUG','67'),('1 STR DUP 0 88 PUT DBUG','X')],wiki+'XGCC&oldid=173111')
    add('myrtle',[(myrtle('print("Hi")'),'Hi'),(myrtle('int a = 6\nprint(a * 7)'),'42'),(myrtle('int a = 5\nrepeat int i = (a - 1) : i == 0 : i-- {\na *= i\n}\nprint(a)'),'120')],'rosettacode.org/wiki/Category:MyrtleScript')

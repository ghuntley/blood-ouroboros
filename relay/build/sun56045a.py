import json,string
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
class Layer(str):pass
octals='☰☱☲☳☴☵☶☷'
def escape(i):return '⁌'+''.join(octals[int(d)] for d in f'{i:03o}')+'⁍'
def encode(s):return s.translate({i:escape(i) for i in range(240)})
def digdata(s):return s.translate({i:escape(i)+')' for i in range(240)})
def vec(s):return s.translate({i:str(i)+',' for i in range(240)})
def table(s,k):return {'yu45':encode,'dig45':digdata,'infinite45':vec}.get(k,str)(s)
head='⌂«»☹писать«“'
tail='”»।☺'
def yu(s):
 s=s.encode().decode("latin1");assert all(ord(c)<240 for c in s)
 raw=s.replace('%','%%')
 v=Layer(head+D.join(encode(t) for t in raw.split(D))+tail);v.raw=raw
 return v
def pad(s):
 return ')'*((-len(s.encode()))%16)
prefix='ñ'+head+pad('ñ'+head)
finish=' \n=\n#'
suffix=tail+pad(tail+finish)+finish
def dig(s):
 v=Layer(prefix+D.join(digdata(t) for t in s.raw.split(D))+suffix);v.raw=s.raw
 return v
def ivprog():
 # Each lane represents one source byte. Interleave the sixteen byte streams.
 rows=['z = x * 0','h = x >> 6','m = x >> 3','m = m & 7','l = x & 7','h = h + 176','m = m + 176','l = l + 176']
 cols=[]
 for j,n in enumerate([226,129,140,226,152,'h',226,152,'m',226,152,'l',226,129,141,41]):
    v='v'+string.ascii_lowercase[j]
    rows.append(v+' = '+('z + '+str(n) if type(n)==int else n+' + 0'));cols.append(v)
 codes=[]
 for chunk in (prefix.encode(),suffix.encode()):
    block=[]
    assert len(chunk)%16==0
    for i in range(0,len(chunk),16):
        sid=240+len(codes)*6+i//16
        block.append(sid);rows.append('q = x == '+str(sid))
        for name,b in zip(cols,chunk[i:i+16]):rows.append(f'{name} = q ? {b} : {name}')
    codes.append(block)
 while len(cols)>1:
    n=len(cols)//2
    for i in range(n):rows.append(f'{cols[i]} = {cols[i]} $ {cols[i+n]}')
    cols=cols[:n]
 rows+=['output = va + 0','z :-(']
 return '# x = (byte)['+''.join(str(i)+',' for i in codes[0]),','.join(map(str,codes[1]))+']\n'+'\n'.join(rows)+'\n'
pre,post=ivprog()
def infinite(s):return pre+D.join(vec(t) for t in s.raw.split(D))+post
def tq(s):
 assert '」' not in s
 return '「'+s.replace('\n','［改行］')+'」'
def tt(s):
 a,b=s.split(D)
 lines=['箱は　「'+D+'」']
 def replace(c,v):lines.append('箱は　置き換え（箱，'+tq(c)+'，'+tq(v)+'）')
 for c in alpha:replace(c,vec(c).translate(str.maketrans('0123456789','GHIJKLMNOP')))
 for i,c in enumerate('GHIJKLMNOP'):replace(c,str(i))
 lines+=['内容は　'+tq(a)+'＆箱＆'+tq(b),'内容を表示']
 return '\n'.join(lines)
def stones(s):
 return '!BC:'+json.dumps(s,ensure_ascii=False).replace('(',r'\u0028').replace(')',r'\u0029')+'\n-1c 4a3 1c\n'
wrap=dict(stones45=stones,tts45=tt,infinite45=infinite,dig45=dig,yu45=yu)
def printyu(expr):return '⌂«»☹писать«“﹪ℤ”¦'+expr+'»।☺'
info={
'stones45':('Sticks and Stones','Stone translation, vector branch and Lithomancer contact trigger','esolangs.org/w/index.php?oldid=84734','!BC:c_AB\n4k5',[
 ('!BC:c_AB\n-1c a65 1c','A'),
 ('!BC:c_AB\n-1c a65 1c 3c a1 -3c','AB'),
 ('!BC:"yes"\n├ -2c ┤ 2c','yes'),
 ('!BC:"no"\n-2c 1c','')]),
'tts45':('ttsneo','Japanese display, assignment, replacement, repeats, arithmetic and concatenation','tts.utopiat.net/docs/manual/basic/string.htm','失敗を表示',[
 ('６×７を表示','42'),
 ('箱は　「ab」\n結果は　置き換え（箱，「a」，「xy」）\n結果を表示','xyb'),
 ('箱は　１\n３回繰り返せ\n箱は　箱＋２\n箱を表示\n繰り返し終わり','357'),
 ('「赤」＆「青」を表示','赤青')]),
'infinite45':('Infinite Vector','Unsigned byte vectors, flag selection, arithmetic, interleaving and conditional exit','esolangs.org/w/index.php?oldid=88202','# output = (byte)[300]\noutput :-(',[
 ('# a = (byte)[60,61]\noutput = a + 5\nz = a * 0\nz :-(','AB'),
 ('# a = (byte)[65,67]\nb = a + 1\noutput = a $ b\nz = a * 0\nz :-(','ABCD'),
 ('# a = (byte)[2]\na = a - 1\noutput = a + 65\na :-(','A'),
 ('# a = (byte)[65,66]\nb = a == 65\noutput = b ? 90 : a\nz = a * 0\nz :-(','ZB')]),
'dig45':('Turtle just want to dig','Single turtle terrain and printing extension','esolangs.org/w/index.php?oldid=171064','abc\n==\n##',[
 ('ñAB \n=\n#','AB'),('ñABCD\n===\n##','AB'),('ñABCZ \n==  \n#>  ','AB CZ'.replace(' ','')),('ñA)B(◇ \n=\n#','AB◇')]),
'yu45':('Юᓂ곧⎔','Mongolian decimal, arithmetic and octal string output','github.com/hornc/-/tree/119d1d2eda2e96d29946e0dfad64a6869ed6c91e','⌂«»☹писать«“A”»।☺',[
 (printyu('᠖×᠗'),'42'),(printyu('᠗᠐−᠕'),'65'),(yu('x!%'),'x!%'),('⌂«»☹писать«“﹪ቁምፊ”¦᠖᠔⨢᠑»।☺','A')])}
compiled=('infinite45','dig45','yu45')
labels={k:[v[0],v[1]+' subset / '+('WASI SDK 35' if k in compiled else 'CPython WASI')] for k,v in info.items()}
bad={k:v[3] for k,v in info.items()}
refs={k:v[2] for k,v in info.items()}
def register(reg):
 for k,v in info.items():
    reg(k,'sun56045a' if k in compiled else 'python',[k] if k in compiled else ['-B','/tools/sun56045a/main.py',k],v[4],refs[k])

import json
D='__INSERT_TABLE__'
class Sheet(str):
    def replace(self,k,v,*args):
        if k==D:return grid(self.payload.replace(D,v))
        return super().replace(k,v,*args)
class Generated(str):pass
def grid(body):
    sep='+'+'-'*len(body)+'+\n'
    return 'GRID:\n'+sep+'|'+body+'|\n'+sep
def estml(s):
    assert s.isascii() and "'" not in s and '|' not in s
    body="QP'"+ "'BP'".join(reversed(s.split('\n')))+"'"
    p=Sheet(grid(body));p.payload=body
    return p
def active(sheet):
    s=sheet.payload
    quote="'"+s.replace("'","''")+"'"
    return "<%\nLOCAL cell,edge\ncell = "+quote+"\nedge = '+' + REPLICATE('-',LEN(cell)) + '+' + CHR(10)\noResponse.Write('GRID:' + CHR(10) + edge + '|' + cell + '|' + CHR(10) + edge)\n%>"
def decl(i):return 'DICK V%d 8'%i+'='*i+'D\n'
def letters(i):return 'GRAB V%d\nWEE\n'%i
def dicts():return ''.join(decl(i) for i in range(128))
def dickdata(s):return s.translate({i:letters(i) for i in range(128)})
def dick(s):
    assert s.isascii()
    x=Generated(dicts()+D.join(dickdata(p) for p in s.split(D)));x.payload=s;return x
def screen(s):
    return ''.join('dtxt\n'+line+'\nnl\n' for line in s.splitlines())
def screendata(s):return s.translate({i:screen(letters(i)) for i in range(128)})
def simple(s):
    x=Generated(screen(dicts())+D.join(screendata(p) for p in s.payload.split(D)))
    x.payload=s.payload;return x
def nim(s):
    return """import strutils
for i in 0..127:
  stdout.write("dtxt\\nDICK V" & $i & " 8" & repeatChar(i,'=') & "D\\nnl\\n")
for c in """+json.dumps(s.payload)+""":
  stdout.write("dtxt\\nGRAB V" & $ord(c) & "\\nnl\\ndtxt\\nWEE\\nnl\\n")
"""
def mops(s):
    parts=[];start=0
    for i,c in enumerate(s):
        if c in [chr(39),";"] or c in '",\n':
            if i>start:parts.append('." '+s[start:i]+'"')
            parts.append(str(ord(c))+' emit');start=i+1
    if start<len(s):parts.append('." '+s[start:]+'"')
    return "int quote 34 put: quote "+" ".join("get: quote emit" if part=="34 emit" else part for part in parts)
wrap=dict(mops53840=mops,nimrod53840=nim,simple53840=simple,dick53840=dick,active53840=active,estml53840=estml)
names=['MOPS','nimrod','SimpleCode','Dick','ActiveVFP','Excellerated Short-Term Memory Loss']
links=['codearchaeology.dev/languages/mops/','github.com/nim-lang/Nim/blob/v0.9.6/lib/system.nim','rosettacode.org/mw/index.php?title=Hello_world/Text&oldid=423581#SimpleCode','esolangs.org/w/index.php?title=Dick&oldid=156275','pldb.io/concepts/activevfp.html','esolangs.org/w/index.php?title=Excellerated_Short-Term_Memory_Loss&oldid=86803']
labels={k:[n,'Independent '+n+' subset / CPython WASI'] for k,n in zip(wrap,names)}
tests={
'mops53840':[('int x 6 put: x get: x 7 * .','42 '),('int a 64 put: a get: a 1 + emit','A'),(':class Point super{ object } int x :m set: put: x ;m :m show: get: x . ;m ;class Point p 9 set: p show: p','9 ')],
'nimrod53840':[('let x = 7\necho x * 6','42\n'),('for c in "AB":\n  stdout.write($ord(c))','6566'),("import strutils\nfor i in 1..3:\n  echo repeatChar(i,'x')",'x\nxx\nxxx\n')],
'simple53840':[('dtxt\nHello world!','HELLO WORLD!'),('dtxt\nA\nnl\ndtxt\nb','A\nB'),('dtxt\nold\nctxt\ndtxt\nnew','NEW')],
'dick53840':[('DICK X 8===D\nGRAB X\nLONGDICK 8==D\nRELEASE X\nPEE','5'),('DICK A 8======D\nGRAB A\nHUGEDICK 8=======D\nPEE','42'),('DICK C 8'+'='*65+'D\nGRAB C\nWEE','A')],
'active53840':[("<%\nLOCAL a\na = 7\noResponse.Write(a*6)\n%>",'42'),("<%\noResponse.Write(REPLICATE('ab',3))\n%>",'ababab'),("<%\noResponse.Write(CHR(65) + CHR(10))\n%>",'A\n')],
'estml53840':[(grid('QPM6 7'),'42'),(grid("QPJ'abc'"),'cba'),(grid("QPLA'xy' 'z' 2"),'z'),("GRID:\n+---+--+\n|P3 |QB|\n+---+--+\n",'3\n')]}
bad=dict(zip(wrap,['int a get: missing .','echo missing','dtxt','GRAB X','<%\noResponse.Write(missing)\n%>',"GRID:\n+---+\n|QP1|\n+--+\n"]))
def register(reg):
    for k,url in zip(wrap,links):reg(k,'python',['-B','/tools/arc53840a/main.py',k],tests[k],url)

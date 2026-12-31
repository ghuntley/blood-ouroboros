import json
D='__INSERT_TABLE__'
def mini(s):return s.translate({i:'>'+chr(i)+'=<' for i in range(128)})
def back(s):return s[::-1].translate({i:'OUT\nPUSH %03d\n'%i for i in range(128)})
class Src(str):pass
def numeric(s,f):
 assert s.isascii()
 v=Src(D.join(f(z) for z in s.split(D)[::-1 if f is back else 1]))
 v.raw=getattr(s,'raw',s)
 return v
def dyn(s,k):return back(mini(s)) if k=='backivy38' else mini(s) if k=='miniivy38' else s
def oot(s):
 t=s.raw
 items=sorted(set(t+'0123456789abcdefX'))
 d='d   ={\n'+'   ,\n'.join(str(ord(c))+'   :\n'+json.dumps(back(mini(c))) for c in items)+'    }\n'
 return d+'s   =\\\n'+json.dumps(t)+'\nr   =\\\ns   [::\n-1   ]\nprint   (\nr   .\\\ntranslate   (\nd   ),\nend   =\n""   )'
def sing(s):return 'Grid\n'+json.dumps(s)+'\n🥖\nInstructions\nSing\nSleep'
def grammar(s):return "start (over) { '"+json.dumps(s)[1:-1].replace("'","\\'")+"' }"
def count(s):return 'Out('+json.dumps(s).replace("'",r'\u0027')+')\n'
wrap={'countivy38':count,'sollux38':grammar,'teto38':sing,'ootivy38':oot,'backivy38':lambda s:numeric(s,back),'miniivy38':lambda s:numeric(s,mini)}
def grid(t):return 'Grid\n2\n3\n4\n🥖\nInstructions\n'+t
records={
 'countivy38':('Countup',154354,'Out expressions and PRINTLN',[('Out(11+23434435)','23434446'),('PRINTLN("hello")\nOut(17+23+2)','hello\n42'),('Out("abc")\nOut("")','abc')],'Out(4+)'),
 'sollux38':('Sollux',163176,'Finite grammar compiler with empty object input',[("a (over) { 'abc' }\nb (a x) { x x }",'abcabc'),("a (over) { 'left' }\nb (a) { '>' a '<' }",'>left<'),("a (over) { 'A' }\nb (a x) { 'B' x }\nc (b) { b b '!' }",'BABA!')],"a (over) { bad }"),
 'teto38':('TetoLang',204060,'Single column grid, memory, movement and singing',[(grid('Write\nSit\nSing'),'4'),(grid('Write\nChud\nSit\nSing'),'5'),(grid('Sing\nSing\nSing'),'432')],grid('What')),
 'ootivy38':('OOTPL',202024,'Line restrictions, named values, expressions, slices and translation',[('print   (\n6   *\n7   )','42\n'),('s   =\\\n"abc"\nprint   (\ns   [::\n-1   ])','cba\n'),('print   (\n"hello"   +\n"!"   )','hello!\n')],'print(4)'),
 'backivy38':('Backwards',204328,'Bottom-up stack and direction changes',[('OUT\nADD\nPUSH 20\nPUSH 22','*'),('OUT\nMUL\nPUSH 11\nPUSH 6','B'),('OUT\nSUB\nPUSH 90\nPUSH 2','X')],'POP'),
 'miniivy38':('MiniUSPL',98581,'Byte FIFO arithmetic and output',[('>A>B+=',chr(131)),('>2>1-$','1'),('>x>y=<=','xy')],'=')}
labels={k:[n,f+' / CPython WASI'] for k,(n,r,f,t,b) in records.items()}
def register(reg):
 for k,(n,r,f,t,b) in records.items():reg(k,'python',['-B','/tools/ivy50638a/main.py',k],t,'esolangs.org/w/index.php?oldid='+str(r))

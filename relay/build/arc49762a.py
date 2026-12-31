import json
D="__INSERT_TABLE__"
def enc(s):
 return ''.join('>%03d.'%ord(x) for x in s)
def stonck(s):
 assert s.isascii()
 return D.join(map(enc,s.split(D)))
def unasm(s):
 l,r=s.split(D)
 def plain(k):return f"""MOV R1, #{k}
:{k}loop
LOAD R2, [R1]
CMP R2, #0
JEQ :{k}done
WRITE R2
ADD R1, R1, #4
JMP :{k}loop
:{k}done
"""
 return '.data\na: .ucs4 "'+l+'"\nb: .ucs4 "'+D+'"\nc: .ucs4 "'+r+'"\n.text\n'+plain('a')+'''MOV R1, #b
MOV R3, #62
MOV R4, #46
:bloop
LOAD R2, [R1]
CMP R2, #0
JEQ :bdone
WRITE R3
DIV R5, R2, #100
ADD R5, R5, #48
WRITE R5
MOD R5, R2, #100
DIV R5, R5, #10
ADD R5, R5, #48
WRITE R5
MOD R5, R2, #10
ADD R5, R5, #48
WRITE R5
WRITE R4
ADD R1, R1, #4
JMP :bloop
:bdone
'''+plain('c')+'HLT\n'
def macro(s):
 assert '/' not in s and s.isascii()
 return 'TITLE SEND\nSEARCH MONSYM\nSTART:: RESET%\n HRROI 1,[ASCIZ /'+s+'/]\n PSOUT%\n HALTF%\n END START\n'
def tvm(s):
 return 'OBJECT CREATE ITEM CONTAINING '+json.dumps(s)+'\nSAY ITEM'
def yoix(s):
 return 'import yoix.stdio.*;\nprintf("%s", '+json.dumps(s)+');\n'
def fid(s):
 assert s.endswith('\n')
 return 'fn main() { println('+json.dumps(s[:-1])+'); }\n'
wrap={'stonck62':stonck,'unasm62':unasm,'macro10':macro,'tvmobj':tvm,'yoix':yoix,'fid':fid}
labels={
'stonck62':['AnotherStonck','stack arithmetic and loops / QuickJS'],
'unasm62':['16×4 bits, ∞ bytes','UnASM-64 sequential integer and UCS-4 subset / QuickJS'],
'macro10':['MACRO-10','PDP-10 accumulators and TOPS-20 output / CPython WASI'],
'tvmobj':['TVM&OBJECT','object arithmetic and line jumps / CPython WASI'],
'yoix':['Yoix','stdio and typed scalars / CPython WASI'],
'fid':['Fid','main, range loops and scalar variables / CPython WASI']}
refs={
'stonck62':'esolangs.org/w/index.php?title=AnotherStonck&oldid=197416',
'unasm62':'esolangs.org/w/index.php?title=16%C3%974_bits,_%E2%88%9E_bytes&oldid=185487',
'macro10':'rosettacode.org/wiki/Hello_world/Text?oldid=423581#MACRO-10',
'tvmobj':'esolangs.org/w/index.php?title=TVM%26OBJECT&oldid=171978',
'yoix':'github.com/att/yoix/blob/1d83e36c004367d910357bc19e6cc064dc3457e1/RELEASE_NOTES.txt#L28-L37',
'fid':'rosettacode.org/wiki/Category:Fid?oldid=422999'}
y='import yoix.stdio.*;\n'
f='fn main() { '
tests={
'stonck62':[('>32%+>1+.','A'),('>64{>1+.}(67)','ABC'),('>33>66!.<.','!B')],
'unasm62':[('.text\nMOV R3, #7\nMUL R4, R3, #10\nWRITE R4\nHLT','F'),('.data\ns: .ucs4 "λa"\n.text\nMOV R1, #s\nLOAD R2, [R1]\nWRITE R2\nHALT','λ'),('.text\nMOV R1, #66\n:l\nWRITE R1\nSUB R1, R1, #1\nCMP R1, #64\nJGT :l\nHLT','BA')],
'macro10':[('GO:: MOVEI 1,100\nADDI 1,2\nPBOUT%\nHALTF%\nEND GO','B'),(macro('PDP'),'PDP'),('A:: MOVEI 2,3\nMOVEI 1,101\nL: PBOUT%\nADDI 1,1\nSOJG 2,L\nHALTF%\nEND A','ABC')],
'tvmobj':[(tvm('AB'),'AB'),('OBJECT CREATE N CONTAINING 21\nINCREASE N BY N\nSAY N','42'),('TVM JUMP TO 3\nSAY 5\nSAY 7','7')],
'yoix':[(y+'int a = 5; printf("%d", 2*a);','10'),(y+'String s = "ab"; printf("%s!", s);','ab!'),(y+'int z = 3; z = z - 2; printf("count=%d\\n", z);','count=1\n')],
'fid':[(f+'println("Ace"); }','Ace\n'),(f+'var x: i64 = 3; for i in 1..=3 { x = x + i; } println(x); }','9\n'),(f+'val x = 4; for i in 1..x { println(i*2); } }','2\n4\n6\n')]}
bad={'stonck62':'+','unasm62':'.text\nJMP :bad','macro10':'A:: BOGUS\nEND A','tvmobj':'SAY Z','yoix':y+'printf("%d", bad);','fid':f+'println(z); }'}
def register(reg):
 for key,examples in tests.items():
  js=key in ('stonck62','unasm62')
  path='/tools/arc49762a/run.'
  args=['--std','--script',path+'js',key] if js else ['-B',path+'py',key]
  reg(key,'qjs' if js else 'python',args,examples,refs[key])

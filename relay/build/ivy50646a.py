import json
D='__INSERT_TABLE__'
class Frame(str):pass
def encode(x,k):
 if k in ('bauto46','night46'):return x.translate({i:f'{i:08b}' for i in range(128)})
 if k=='a0a046':return x.translate({i:f'P{i}\n' for i in range(128)})
 if k=='ds46':return x.translate({i:f'{i}x x. ' for i in range(128)})
 return x
def frame(x,k):
 assert x.isascii()
 y=Frame(D.join(encode(t,k) for t in x.split(D)))
 y.original=x
 return y
def night(x):
 y=Frame('000-'+frame(x,'night46'))
 y.original=x
 return y
def bauto(x):
 assert x.startswith('000-')
 y=Frame('1\nAB01-H\nA=H000-\nB='+x[4:]+'\nAB')
 y.original=x.original
 return y
def gravity(x):
 from goteamw import single
 a,b=bauto(night(D)).split(D)
 chars=sorted(set(x.original+'0123456789abcdefX;z=+x'+chr(92)))
 bits=','.join(single(c)+':'+single(f'{ord(c):08b}') for c in chars)
 return "func main(){var t=["+bits+"];System.put("+single(a)+");for(var c in "+single(x.original)+"){System.put(t[c]);}System.put("+single(b)+");}\n"
def cls(x):return 'class Main { function void main() { '+x+' return; } }'
def jack(x):
 a,b=x.split(D)
 return cls('var String s; var int i; do Output.printString("'+a+'"); let s="'+D+'"; let i=0; while (i<s.length()) { do Output.printInt(s.charAt(i)); do Output.printString("x x. "); let i=i+1; } do Output.printString("'+b+'");')+'\n'
def emoji(x):
 assert '🔤' not in x
 return '🔤'+x[:1]+'🔤🔤'+x[1:]+'🔤🔗'
wrap=dict(bauto46=bauto,night46=night,a0a046=lambda x:frame(x,'a0a046'),ds46=lambda x:frame(x,'ds46'),jack46=jack,emog46=emoji)
def berry(x):
 from goteamw import single
 table=','.join("'P"+str(i)+"'" for i in range(128))
 return "import string; var t=["+table+"]; var s="+single(x.original)+"; var b=[]; var i=0; while i<size(s) if size(b)>0 b.push('\\n') end b.push(t[string.byte(s[i])]); if size(b)>=255 || i==size(s)-1 print(b.concat()); b=[] end i=i+1 end\n"
labels={};refs={};bad={};controls={}
def add(k,n,r,desc,tests,neg):
 labels[k]=[n,desc+' / CPython WASI']
 refs[k]=('esolangs.org/w/index.php?title='+n.replace(' ','_')+'&oldid='+str(r)) if type(r)==int else r
 controls[k]=tests;bad[k]=neg
add('a0a046','A0A0',170579,'Queue mutation, branches and integer operands',[
 ('S2V3O0\nG-1G-1','5'),('M7V6O0\nG-1G-1','42'),('P321\nP66','AB'),('C2\nO7\nO9','7')],'S!')
add('bauto46','B automaton',97004,'Constant deletion tag systems with H halt',[
 ('1\n123H\n1=3321H\n2=331\n3=33\n123','3313333333313321'),('2\nABCH\nA=HCB\nB=H\nABBB','CB'),('1\nABH\nA=HB\nAA','BB')],'0\nAH\nA=AH\nA')
add('night46','Night Shift',104165,'Priority bit rewrite rules, MSB first byte packing',[
 ('000-01\n01-01000001','A'),('000-001\n01-1000010','B'),('000-1\n1-00101010','*')],'111-2')
add('ds46','2ds',100265,'Two-dimensional byte stack, registers and ALU',[
 ('7x 6y yb xa * ax x.','*'),('255y ya 66x xb + ay y.','A'),('80x 32y yb xa - ax x.','0')],'1x bad')
add('jack46','Jack','www.nand2tetris.org/_files/ugd/44046b_a89c06efcef3491cafb42fb76cc95dc0.pdf','Jack Main, local expressions, loops and Output API',[
 (cls('var int n; let n=6*7; do Output.printInt(n);'),'42'),(cls('var int i; let i=3; while (i>0) { do Output.printInt(i); let i=i-1; }'),'321'),(cls('var String s; let s="ab"; do Output.printInt(s.charAt(1)); do Output.printString(s);'),'98ab')],cls('do Output.printInt(missing);'))
add('emog46','EmojiGolf',191800,'Integer, string, list and stack expressions with result rendering',[
 ('6 7✖️','42'),('3 10➖','7'),('🔤Up🔤🔣!🔗','Up!'),('📁1➡️2➡️','[1, 2]')],'🔤unterminated')
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/ivy50646a/main.py',k],controls[k],refs[k])

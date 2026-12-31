D='__INSERT_TABLE__'
class Program(str):pass
def name(i):return chr(65+i//26)+chr(65+i%26)
def define(k,x,n=1):
 return ''.join(f'{n+j} {line}\n' for j,line in enumerate([f'DEFINE /{k} AS A DATE: DAY',f"..YEAR='{x}'","..MONTH='JAN'","..DAY='1'",'MIDNIGHT']))
init=''.join(define(name(i),i,i*5+1) for i in range(256))
tails=[' PRINT ASCII /'+name(i)+'\n' for i in range(256)]
def render(s,n):
 b=s.encode()
 return "".join("".join(str(j)+tails[c] for j,c in enumerate(b[i:i+16384],n+i)) for i in range(0,len(b),16384))
def date(s):
 a,b=s.split(D)
 p=Program(init+render(a,10000000)+D+render(b,90000000))
 p.raw=s;return p
def dyn(d,k):return render(d,50000000)
def asm(data,code):
 return '.data\n'+data+'\n.text\n.literal_position\n.globl _start\n_start:\n'+code+'\nmovi a2,118\nmovi a6,0\nsyscall\n'
def quote(t):return '.ascii "'+''.join(chr(c) if 32<=c<=126 and chr(c) not in '"\\`' else '\\'+format(c,'03o') for c in t.encode())+'"'
def write(label,n):return f'movi a2,13\nmovi a6,1\nmovi a3,{label}\nmovi a4,{n}\nsyscall'
def xt(t):
 a,b=t.raw.split(D)
 assert '\0' not in a+b
 data=['init:',quote(init),'names:',quote(''.join(map(name,range(256))))]
 code=[write('init',len(init))]
 for v,s in zip('159',[a,D,b]):
  data+=['src'+v+':',quote(s),'.byte 0','line'+v+':',quote(v+'0000000'+tails[0])]
  code.append(f'''movi a7,src{v}
movi a8,line{v}
movi a9,names
loop{v}:
l8ui a10,a7,0
beqz a10,end{v}
addi a7,a7,1
slli a10,a10,1
add a10,a9,a10
l8ui a11,a10,0
s8i a11,a8,22
l8ui a11,a10,1
s8i a11,a8,23
{write('line'+v,25)}
addi a12,a8,7
movi a13,58
carry{v}:
l8ui a11,a12,0
addi a11,a11,1
s8i a11,a12,0
bne a11,a13,loop{v}
movi a11,48
s8i a11,a12,0
addi a12,a12,-1
j carry{v}
end{v}:''')
 return asm('\n'.join(data),'\n'.join(code))
labels={'xt5801':['Tensilica','Xtensa scalar assembly and Linux output subset / WASI C'],'dt5801':['DateTri','Calendar definitions, year calculations and ASCII / WASI C']}
wrap={'xt5801':xt,'dt5801':date}
transforms={'dt5801'}
bridges={}
bad={'xt5801':asm('.byte 0','bad'),'dt5801':define('A',42)+'4 PRINT ASCII /A\n'}
def register(reg):
 reg('xt5801','sky58001a',['xt5801'],[
 (asm('msg:\n'+quote('Yes'),'movi a2,13\nmovi a6,1\nmovi a3,msg\nmovi a4,1\naddi a4,a4,2\nsyscall'),'Yes'),
 (asm('foo:\n.byte 65','movi a7,foo\nl8ui a8,a7,0\naddi a8,a8,1\ns8i a8,a7,0\n'+write('foo',1)),'B'),
 (asm('s:\n'+quote('x'),'movi a7,2\nrepeat:\n'+write('s',1)+'\naddi a7,a7,-1\nbnez a7,repeat'),'xx')],'github.com/espressif/xtensa-isa-doc')
 reg('dt5801','sky58001a',['dt5801'],[
 (define('DAY',321)+'6 PRINT ASCII /DAY\n','A'),
 (define('V',35)+'6 ADD YEAR OF /V TO YEAR OF /V\n7 PRINT ASCII /V\n','F'),
 (define('D',9)+define('Y',10,6)+'11 MULTIPLY YEAR OF /D TO YEAR OF /Y\n12 PRINT ASCII /Y\n','Z')],'esolangs.org/w/index.php?oldid=126266')

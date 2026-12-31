import json
D='__INSERT_TABLE__'
HEADER="""with HAT; use HAT;
procedure Main is
  procedure E (Value : in Integer) is
    J : Integer := Value;
    Alphabet : constant String (1 .. 16) := "0123456789abcdef";
    Chunk : String (1 .. 15);
  begin
    for I in reverse 1 .. 15 loop
      Chunk (I) := Alphabet (1 + J mod 16);
      J := J / 16;
    end loop;
    Put (Chunk);
  end E;
begin
"""
WIDTH=16
HEADER=HEADER[:-6]+'  procedure B ('+', '.join('A'+str(i) for i in range(WIDTH))+' : in Integer) is\nbegin\n'+''.join('E(A'+str(i)+');\n' for i in range(WIDTH))+'end B;\nbegin\n'
def expand(d):
 assert all(c in '0123456789abcdefX' for c in d)
 def one(t):
  m=len(t)//240*240
  k=len(t)//15*15
  return (''.join('B('+','.join('16#'+t[j:j+15]+'#' for j in range(i,i+240,15))+');\n' for i in range(0,m,240,))+''.join('E(16#'+t[j:j+15]+'#);\n' for j in range(m,k,15))+('Put("'+t[k:]+'");\n' if k<len(t) else ''))
 from itertools import groupby
 slots=d.split('X')
 out=[]
 for t,run in groupby(slots[:-1]):
  n=sum(1 for _ in run)
  if n>1:out.append('for K in 1 .. '+str(n)+' loop\n')
  out.append(one(t)+'Put("X");\n')
  if n>1:out.append('end loop;\n')
 return ''.join(out)+one(slots[-1])
def literals(t):
 assert t.isascii()
 out=''
 for j,x in enumerate(t.split('\n')):
  if j:out+='New_Line;\n'
  for k in range(0,len(x),400):
   out+='Put ("'+x[k:k+400].replace('"','""')+'");\n'
 return out
def ada(t):
 a,b=t.split(D)
 return HEADER+literals(a)+D+literals(b)+'end Main;\n'
def io(s):
 a,b=s.split(D)
 text=(json.dumps(a)+r''' print;d:="__INSERT_TABLE__";v:=d split("X");r:=0;v foreach(i,t,r=r+1;last:=i+1==v size;emit:=if(last,true,if(i+2==v size,true,t!=v at(i+1)));if(emit,if(r>1,"for K in 1 .. " print;r print;" loop\n" print);m:=(t size/240) floor*240;if(m>0,for(j,0,m-1,240,"B(" print;for(k,j,j+225,15,if(k>j,"," print);"16#" print;t exSlice(k,k+15) print;"#" print);");\n" print));if(t size>m,for(j,m,t size-1,15,if(j+15<=t size,"E(16#" print;t exSlice(j,j+15) print;"#);\n" print,"Put(\"" print;t exSlice(j) print;"\");\n" print)));if(last==false,"Put(\"X\");\n" print);if(r>1,"end loop;\n" print);r=0));'''+json.dumps(b)+' print').replace('#',r'\x23')
 return ''.join(('\\x%02x'%ord(c)) if c in 'CDFGHJKMOPQUVWYZ@' else c for c in text)
wrap={'io':io,'ada':ada}
labels={'ada':['Ada','HAC Ada Compiler (Ada subset) / WASI']}
def register(reg):
 reg('ada','worldada',[],[('with HAT; use HAT; procedure Main is begin Put (6*7,0); New_Line; end Main;','42\n'),('with HAT; use HAT; procedure Main is begin Put_Line ("Hello!"); end Main;','Hello!\n')],'github.com/zertovitch/hac')

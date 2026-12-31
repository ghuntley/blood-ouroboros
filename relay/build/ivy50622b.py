import worldada,arc49708a
D='__INSERT_TABLE__'
def refs(s):return ''.join(str(c)+' ' for c in s.encode())
def emit(s):
 o=Frame(''.join(f'{n}={n}\n' for n in range(1,128))+'a'+D.join(refs(x) for x in s.split(D)))
 o.origin=s
 return o
class Frame(str):pass
def ada(s,upload):
 if not hasattr(s,'origin'):return upload(s)
 a,b=s.origin.split(D)
 src=upload(D)
 # Preserve the batched integer-to-string path and its digit order.
 bound=src.index('  procedure Emit')
 body=src.index('  procedure E (')
 prefix=src[:bound].replace('0 .. 15','0 .. 127')+"""  procedure Emit (Data : in VString) is
  begin
    for I in 1 .. Length (Data) loop
      Put (Codes(Character'Pos(Element(Data,I))));
    end loop;
  end Emit;
  procedure P (Data : in VString) is
  begin
    for I in 1 .. Length (Data) loop
      Put (Character'Pos(Element(Data,I)),0);
      Put (" ");
    end loop;
  end P;
"""
 code=src[body:src.index('  Codes(0) :=')]
 startup=''.join('Codes('+str(i)+'):=+"'+refs(arc49708a.emit(c))+'";\n' for i,c in enumerate('0123456789abcdef'))
 startup+="""for I in 0 .. 9 loop
  Codes(I+48):=Codes(I);
end loop;
for I in 10 .. 15 loop
  Codes(I+87):=Codes(I);
end loop;
Codes(88):=+"61 56 56 62 ";
for I in 1 .. 127 loop
  Put(I,0); Put("="); Put(I,0); New_Line;
end loop;
Put("a");
"""
 def lit(s):return worldada.literals(s).replace('Put ("','P (+"').replace('New_Line;', 'Put ("10 ");')
 # Ada identifiers are case insensitive. Lowercase the code outside
 # quotations and join statements to avoid repeated upstream escapes.
 import re
 def compact(t):
  pieces=re.split(r'("[^"]*")',t)
  for j in range(0,len(pieces),2):
   pieces[j]=re.sub(r'\s*([(),;])\s*',r'\1',' '.join(pieces[j].lower().split()))
  result=[]
  for part in ''.join(pieces).split(';'):
   if not result or len(result[-1])+len(part)>110:result.append('')
   if part:result[-1]+=part+';'
  return '\n'.join(result)
 return compact(prefix+code+startup)+'\n'+lit(a)+D+lit(b)+'end main;\n' 
def table(d):return d.translate({i:refs(arc49708a.emit(chr(i))) for i in range(128)})
wrap={'reglike22':emit}
labels={'reglike22':['RegLike','Numbered registers, conditional jump, increment and vector ASCII output / WASI SDK 35']}
tests=[('0=64\n0\na0','A'),('1=66\n2=1\n2 5\n1\na1 1','CC'),('0=0\n0 4\n0=42\n1=97\na1','a')]
def register(reg):
 reg('reglike22','ivy50622b',[],tests,'esolangs.org/wiki/RegLike')

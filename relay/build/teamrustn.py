import json
def inject(s):
 assert s.endswith('\n') and 'ZZ;' not in s
 return 'send ZZ\nskip\nZZ;\n'+s+'ZZ;\n'
def bleh(s):return '^:std::io; main := io::print('+json.dumps(s,ensure_ascii=False)+');'
def comb(s):return 'R'+D.join(t.replace('L','LL').replace('D','LD') for t in s.split(D))
D='__INSERT_TABLE__'
def six(c):
 n=ord(c)
 if n>=20:
  count=(n+5)//6
  fives=count*6-n
  return '6'*(count-fives)+'5'*fives+'A1'
 return '5'*(n//5)+'62'*(n%5)+'A1'
class Tape(str):
 def __new__(cls,s):
  assert s.isascii() and s.count(D)==1
  body=D.join(''.join(map(six,part)) for part in s.split(D))
  item=str.__new__(cls,body+'0')
  item.target=s
  return item
def stisp(tape):
 item=str.__new__(Tape,'x -> emit[] = x; '+tape+' -> emit[]')
 item.target=tape.target
 return item
def tengo(s):
 assert '`' not in s.target
 return '''fmt:=import("fmt");txt:=import("text");a:=[];for i:=0;i<128;i++{if i<20{a=append(a,txt.repeat("5",i/5)+txt.repeat("62",i%5)+"A1")}else{n:=(i+5)/6;k:=n*6-i;a=append(a,txt.repeat("6",n-k)+txt.repeat("5",k)+"A1")}};fmt.print("x -> emit[] = x; ");b:=[];for _,c in bytes(`'''+s.target+'''`){b=append(b,a[int(c)]);if len(b)>4095{fmt.print(txt.join(b,""));b=[]}};fmt.print(txt.join(b,""));fmt.print("0 -> emit[]")'''
wrap={'six_five':Tape,'stisp':stisp,'tengo':tengo,'inject':inject,'combientiem':comb,'bleh':bleh}
rows=[
 ('six_five','6-5',('6666666A','*'),('8145555555555555A','A')),
 ('stisp','Stisp',('x -> emit[] = x; 123 -> emit[]','123'),('X','X')),
 ('inject','Inject',(inject('hi\n'),'hi\n'),(inject('ab\ncd\n'),'ab\ncd\n')),
 ('combientiem','Combientièm',('RHello','Hello'),('NqLLLD','LD')),
 ('bleh','Bleh',(bleh('hi'),'hi'),('^:std::io; main := io::print("a","b");','ab')),
]
labels={n:[name,'Ouroboros Rust' if n=='six_five' else 'bangyen/esolangs'] for n,name,*_ in rows}
def register(reg):
 for n,_,a,b in rows:
  host,args=('teamrustn',[n]) if n=='six_five' else ('python',['-B','/tools/esohost/main.py',n])
  reg(n,host,args,[a,b],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/'+n)

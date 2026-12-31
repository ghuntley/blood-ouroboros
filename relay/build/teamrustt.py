from json import dumps as q
D='__INSERT_TABLE__'
def dec(c):return f'-2 {ord(c)+3} 0 '
def cm(c):return f'a[lineNumber]=zx+v{366 if c=="n" else ord(c)},DO PRINT.\n'
encoders={'decleq':dec,'collatz_multiverse':cm}
def mk(s,name):
 assert s.isascii() and s.count(D)==1
 head='0 0 131 '+' '.join(map(str,range(128)))+' ' if name=='decleq' else ''.join(f'v{i}=zx+lineNumber,NOT PRINT.\n' for i in range(1,367))
 item=Generated(head+D.join(''.join(map(encoders[name],part)) for part in s.split(D)))
 item.target=s
 return item
class Generated(str):pass
def anko(item):
 return '''a=[];h=`0 0 131 `;for i=0;i<128;i++ {a+=[`-2 `+toString(i+3)+` 0 `];h+=toString(i)+` `};x=toByteSlice('''+q(item.target)+''');y=h;i=0;for c in x {y+=a[c];i++;if i%64==0{print(y);y=``}};y'''
def goby(item):
 return '''s=[];r=(1..366).to_a;r.each do |i|;s.push("v"+i.to_s+"=zx+lineNumber,NOT PRINT.\\n");end;a=[];t=(0..127).to_a;t.each do |i|;a.push("a[lineNumber]=zx+v"+i.to_s+",DO PRINT.\\n");end;a[110]="a[lineNumber]=zx+v366,DO PRINT.\\n";'''+q(item.target)+'''.each_byte do |b|;s.push(a[b]);end;print(s.join(""))'''
wrap=dict(anko=anko,goby=goby,decleq=lambda s:mk(s,'decleq'),collatz_multiverse=lambda s:mk(s,'collatz_multiverse'))
ex='A=zx+lineNumber,NOT PRINT.\nA=lineNumber x+A,NOT PRINT.\nA=lineNumber x+z,NOT PRINT.\n'
rows=[
 ('decleq','Decleq',('-2 2 65','A'),('5 5 0 -2 5 67','B')),
 ('collatz_multiverse','Collatz Multiverse',(ex+'A=lineNumber x+z,DO PRINT.','$'),(ex+'A=lineNumber x+lineNumber,DO PRINT.','(')),
]
labels={n:[name,'Ouroboros Rust'] for n,name,*_ in rows}
def register(reg):
 for n,_,a,b in rows:
  reg(n,'teamrustt',[n],[a,b],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/'+n)

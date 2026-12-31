from json import dumps
def oxy(s):
 assert s.endswith('\n')
 s=s[:-1]
 literal=dumps(s,ensure_ascii=False)
 markers='?q/'
 if s.count(chr(92))>1024 and not any(m in s for m in markers):
  # Only compress literals, with markers excluded from the hex/X relay table.
  for n,m in zip((1024,64,4),markers):
   s=s.replace(chr(92)*n,m)
  literal=dumps(s,ensure_ascii=False)
  for n,m in zip((1024,64,4),markers):
   repl=dumps(chr(92))+'.repeat('+str(n)+')'
   literal+='.replace("'+m+'",'+repl+')'
 return 'fn main() { io::println('+literal+'); }\n'
wrap={'oxy':oxy}
labels={'oxy':['Oxy','sabinbajracharya/Oxy']}
def register(reg):
 reg('oxy',"teamrustja",[],[('fn main() { var x = [6]; var y = x; y[0] = 42; io::println(x[0]); }', '42\n'), ('fn main() { io::println("Hi"); }', 'Hi\n'), ('fn main() { io::println("a\\nb"); }', 'a\nb\n')],'github.com/sabinbajracharya/Oxy')

from json import dumps
def nawia(s):
 assert s.endswith('\n')
 s=s[:-1]
 literal=dumps(s,ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')
 markers='~#&'
 if s.count(chr(92))>1024 and not any(m in s for m in markers):
  # Only compress literals, with markers excluded from the hex/X relay table.
  for n,m in zip((1024,64,4),markers):
   s=s.replace(chr(92)*n,m)
  literal=dumps(s,ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')
  for n,m in zip((1024,64,4),markers):
   repl=dumps(chr(92))+'.repeat('+str(n)+')'
   literal+='.replace("'+m+'",'+repl+')'
 return 'fn main() { print('+literal+') }\n'
wrap={'nawia':nawia}
labels={'nawia':['Nawia','zorzalabs/nawia']}
def register(reg):
 reg('nawia',"teamrustji",[],[('fn main() {\n let n = 6\n print("{n * 7}")\n}', '42\n'), ('fn main() { print("Hi") }', 'Hi\n'), ('fn main() { print("a\\nb") }', 'a\nb\n')],'github.com/zorzalabs/nawia')

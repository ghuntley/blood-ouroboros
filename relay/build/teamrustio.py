from json import dumps
def sorrel(s):
 assert s.endswith('\n')
 s=s[:-1]
 marker='#'
 while '"'+marker in s:marker+='#'
 compressed=s.count(chr(92))>=1024 and not any(c in s for c in '?%/')
 if compressed:
  for n,m in zip((1024,32,1),'?%/'):
   s=s.replace(chr(92)*n,m)
 literal='r'+marker+'"'+s+'"'+marker
 if compressed:
  for n,m in zip((1024,32,1),'?%/'):
   literal+='.replace("'+m+'","\\\\".repeat('+str(n)+'))'
 return 'print('+literal+')\n' 
wrap={'sorrel':sorrel}
labels={'sorrel':['Sorrel','michaelzdan95-sudo/sorrel']}
def register(reg):
 reg('sorrel',"teamrustio",[],[('let n = 6 * 7\nprint("answer {n}")', 'answer 42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/michaelzdan95-sudo/sorrel')

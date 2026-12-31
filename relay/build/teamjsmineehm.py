def say(s):
 assert s.endswith('\n') and '/*' not in s and '\r' not in s
 pre='@ var slash = (("x" , "y") as string at 2 substringTo 3)\n' if chr(92) in s else ''
 def join(parts):
  if len(parts)==1:return parts[0]
  m=len(parts)//2
  return '('+join(parts[:m])+' + (@.slash) + '+join(parts[m:])+')'
 def line(t):
  parts=['"'+u.replace('"',chr(92)+'"')+'"' for u in t.split(chr(92))]
  return 'IO print '+join(parts)+'\n'
 return pre+''.join(map(line,s[:-1].split('\n')))
wrap={'hilvl':say}
labels={'hilvl':['hilvl','holgerl/hilvl / QuickJS']}
tests=[('@ var foo = (2 + 40)\nIO print (@.foo)','42\n'),('IO print ("abcdef" at 2 substringTo 5)','cde\n')]
def register(reg):
 reg('hilvl','qjs',['--std','--script','/tools/teamjsmineehm-hilvl.js'],tests,'github.com/holgerl/hilvl/tree/13563328e0c2a9947f1c1174168f97a0a89444fc')

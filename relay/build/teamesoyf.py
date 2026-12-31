import re
def spudworks(s):
 assert s.endswith('\n') and '"' not in s and r'\n' not in s
 return 'say "'+s[:-1]+'"\n'
def appleseed(s):
 assert s.endswith('\n')
 actions=[]
 for p in re.split(r'("|\\(?=n))',s[:-1]):
  if not p:continue
  value='(chr '+str(ord(p))+')' if p in ('"','\\') else '(q '+chr(96)+p.replace(chr(96),chr(96)*2)+chr(96)+')'
  actions.append('(write! '+value+')')
 return '(def start! (lambda (e) (list '+' '.join(actions)+' (write! newline))))\n'
wrap={'spudworks':spudworks,'appleseed':appleseed}
labels={'spudworks':['Spud','SpudWorks-Labs/Spud']}
def register(reg):
 reg('spudworks','python',['-B','/tools/teamesoyf/relay.py'],[('say "Hello" + " world!"','Hello world!\n'),('x = 39\ny = 3\nsay x + y\n','42\n')],'github.com/SpudWorks-Labs/Spud/tree/beec2be5d92ce7ea403f50db4c371c0c82ae40b0')

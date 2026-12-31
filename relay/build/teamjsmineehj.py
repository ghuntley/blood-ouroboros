import re
def say(s):
 assert s.endswith('\n') and ';;' not in s
 space=next((chr(c) for c in range(33,127) if not chr(c).isalnum() and chr(c) not in s and chr(c) not in '";[]'),'%:$')
 assert space not in s
 t=s[:-1].replace(' ',space)
 pairs=[]
 for n in (4096,512,64,8):
  key='~Z'+str(n)+'~'
  run=chr(92)*n
  if key in t or t.count(run)<2:continue
  smaller=t.replace(run,key)
  if smaller.replace(key,run)!=t:continue
  t=smaller
  pairs.append((key,n))
 parts=[('.["";"constructor";"fromCharCode"]['+str(ord(p))+']') if p in ['"','\n','\t','\r'] else '"'+p+'"' for p in re.split('(["\n\t\r])',t)]
 expr=parts[0] if len(parts)==1 else '~['+';'.join(parts)+']'
 for key,n in reversed(pairs):
  expr='.['+expr+';"replaceAll"]["'+key+'";.[.["";"constructor";"fromCharCode"][92];"repeat"]['+str(n)+']]'
 if ' ' in s:expr='.['+expr+';"replaceAll"]["'+space+'";.["";"constructor";"fromCharCode"][32]]'
 return 'printout['+expr+']\n'
wrap={'hyperlight':say}
labels={'hyperlight':['Hyper Light','AT-290690/hyper-light / QuickJS']}
tests=[(':= [sq; -> [n; *[n;n]]]; printout[sq[7]]','49\n'),('printout[?[>[5;4];~["abc";"def"];"bad"]]','abcdef\n')]
def register(reg):
 reg('hyperlight','qjs',['--std','--script','/tools/teamjsmineehj-hyperlight.js'],tests,'github.com/AT-290690/hyper-light/tree/54a7ff8df0eebab8355682a16317e86a38c118e9')

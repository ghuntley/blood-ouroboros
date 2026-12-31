import re
def six10(s):
 assert s.endswith('\n')
 fragments=[]
 for p in re.split(r"""(["'\s])""",s[:-1]):
  if not p:continue
  if p in ('"',"'") or p.isspace():fragments.append('chr('+str(ord(p))+')')
  else:fragments.append("'"+p.replace('\\','\\\\')+"'")
 return 'print('+'+'.join(fragments)+')\n'
def eidos(s):
 assert s.endswith('\n') and '"' not in s
 return 'func main(){'+''.join('print("'+line+'");' for line in s.splitlines())+'} \n'
wrap={'eidos':eidos,'six10':six10}
labels={'eidos':['Eidos','bocaletto-luca/Eidos']}
def register(reg):
 reg('eidos','python',['-B','/tools/teamesoyn/main.py'],[('func main(){print("Hello, World!");}','Hello, World!\n'),('func main(){let x=6;print(x*7);}','42\n'),(eidos('a\nb\n'),'a\nb\n')],'github.com/bocaletto-luca/Eidos/tree/046b19ddb9c47c85a0055d8f333d473e96750e84')

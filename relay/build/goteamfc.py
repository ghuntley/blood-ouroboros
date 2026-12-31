from goteaml import line
def vak(s):
 t=line(s)
 assert '\r' not in t and '\n' not in t
 undo=[]
 for code,n in [(92,256),(92,16),(92,4),(92,1),(34,1),(39,1)]:
  old=chr(code)*n
  if old not in t:continue
  marker='~v'+str(n if code==92 else code)+'~'
  assert marker not in t
  t=t.replace(old,marker)
  literal="'"+chr(92)*(2*n)+"'" if n>1 else "वर्णः("+str(code)+")"
  undo.append((marker,literal))
 t="'"+t+"'"
 for m,v in undo:
  t="संयोज(विभज("+t+",'"+m+"'),"+v+")"
 return 'मुद्रय('+t+')।\n'
def brewin(s):
 t=line(s)
 assert '"' not in t and '\n' not in t
 return 'func main() { print("'+t+'"); }\n'
wrap={'brewin':brewin}
labels={'brewin':['Brewin','UCLA CS 131 / jeounggene/brewin-interpreter']}
def register(reg):
 reg('brewin','python',['-B','/tools/goteamfc/brun.py'],[('func main() { print(6 * 7); }','42\n'),(brewin('abc\n'),'abc\n')],'github.com/jeounggene/brewin-interpreter')

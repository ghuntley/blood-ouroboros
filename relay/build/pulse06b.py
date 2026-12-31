import re
def emit(s):
 assert s.isascii()
 code=[]
 for piece in re.split(r'(["\\])',s):
  if not piece:continue
  lit="'"+piece+"'" if piece in ('"','\\') else '"'+piece.replace('\n','\\n')+'"'
  code.append(lit+' X.Show')
 return '$Play ($Main ("X" Include '+' '.join(code)+'))\n'
wrap={'xso':emit}
labels={'xso':['X.so','Independent X.so and XCore subset / QuickJS']}
def register(reg):
 reg('xso','qjs',['--std','--script','/tools/pulse06b.js'],[
 ('$Calc ($Main ("X" Include 6 7 X.Mul X.Show))','42'),
 ('$Out ($Main ("X" Include "A" "B" X.Add X.Show))','AB'),
 ('$Loops ($Echo ("!" X.Show) $Main ("X" Include "Echo" 3 X.Repeat))','!!!'),
 ('$Memory ($Main ("X" Include 9 "x" X.Variable.Set "x" X.Variable.Get X.Duplicate X.Mul X.Show))','81'),
 ('$Check ($Ok ("yes" X.Show) $Main ("X" Include "Ok" 1 X.If))','yes'),
 (emit('a"\n\\test!'),'a"\n\\test!')
 ],'github.com/AnotherTest/X.so')
bad=[b'$Bad ($Main ( 3 X.Show ))',b'$Bad ($Main ("X" Include X.Pop))',b'$NoMain ()']

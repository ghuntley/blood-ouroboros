import re
def remylang(s):
 # The print builtin processes escapes after evaluation. Separate the
 # second letter of each would-be escape and print quotes as characters.
 def emit(x):
  if x=='"':return "print('"+x+"');"
  return 'print("'+x.replace(chr(92),chr(92)*2)+'");'
 parts=re.split(r'("|(?<=\\)(?=[nrt]))',s)
 return ''.join(emit(x) for x in parts if x)+'\n'
wrap={'remylang':remylang}
labels={'remylang':['RemyLang','SamuelBleau/RemyLang']}
def register(reg):
 reg('remylang','teamrusthj',[],[('func add(Int a, Int b) { print(a+b); } add(40,2);','42'),("print('\"');",'"'),('print("a\\nb");','a\nb')],'github.com/SamuelBleau/RemyLang')

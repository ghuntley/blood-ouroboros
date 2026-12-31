def pzcode(s):
 assert s.endswith('\n') and not any(x in s for x in "+-*/%'")
 return "say '"+s[:-1]+"'\n"
def natscript(s):
 from pymmp20 import natscript as emit
 text=emit(s)
 for ch in "+-*/%'":
  text=text.replace(ch,chr(92)+'x%02x'%ord(ch))
 return text
wrap={'pzcode':pzcode}
labels={'pzcode':['PZCode','CsrrLikesCodingstuff/PZCode-Language']}
def register(reg):
 reg('pzcode','python',['-B','/tools/pymmp25/run.py'],[('store 7 in n\nsay n * 6\n','42\n'),('repeat 2: say "go"\n','go\ngo\n'),(pzcode('a"b\n'),'a"b\n')],'github.com/CsrrLikesCodingstuff/PZCode-Language')

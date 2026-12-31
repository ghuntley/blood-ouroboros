labels={'super_snusp':['Super SNUSP','Ouroboros Rust']}
def register(reg):
 reg('super_snusp','teamrustal',['super_snusp'],[('"6{7*#','42'),('"A.>66.<.','ABA')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/super_snusp')
def compact(item):
 def code(s):
  text=s.replace('&','&amp;').replace("'","''").replace('"','&quot;')
  if '~Z' in text:raise ValueError("marker collision")
  text=text.replace(chr(92)*32,'~Z')
  expr="replace('"+text+"','~Z','"+chr(92)*64+"')"
  return "string-join(for $x in string-to-codepoints("+expr+") return concat($x,'.'),'')"
 left,right=item.target.split('__INSERT_TABLE__')
 return "concat('&quot;',"+code(left)+",replace(replace('__INSERT_TABLE__','([0-9])','$1#'),'([a-fX])','$1.'),"+code(right)+")"
def emit(c):
 return c+'#' if c.isdigit() else c+'.'
def super_snusp(s):
 from teamrustx import Generated
 return Generated(s,lambda c:str(ord(c))+'.','"')
wrap={'super_snusp':super_snusp,'xquery':compact}

from json import dumps
import teamrustx
def abyss(s):
 assert s.endswith('\n')
 return 'unveil('+dumps(s[:-1],ensure_ascii=False)+');\n'
class Gabe(str):
 def __new__(cls,s):
  assert '"' not in s
  t=str.__new__(cls,'"'+s+'"')
  t.target=s.target
  return t
def grol(s):
 return 'print(`"`);'+teamrustx.grol(s)+';print(`"`)'
wrap={'gabelang':Gabe,'abyss':abyss,'grol':grol}
teamrustx.encoders['gabelang']=teamrustx.nand
labels={'gabelang':['Gabelang','gabelang'],'abyss':['AbySS','abyss-interpreter']}
def register(reg):
 reg('gabelang','teamrustbk',['gabelang'],[('6*7','42'),('"a"+"b"','ab')],'github.com/buxogabriel/gabelang')
 reg('abyss','teamrustbk',['abyss'],[('unveil(6*7);','42\n'),('unveil("Hi");','Hi\n')],'github.com/liebe-magi/abyss-lang')

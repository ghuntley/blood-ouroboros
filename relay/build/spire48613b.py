import re
def justif(s):
 assert s.isascii()
 parts=['.1=34','.2=91','.3=93','.4=10']
 for piece in re.split('(["\\[\\]\\n])',s):
  if not piece:continue
  if piece in ['"','[',']','\n']:parts.append('>.'+str('"[]\n'.index(piece)+1))
  else:parts.extend(['.0="'+piece+'"','>.0'])
 return ','.join(parts)+'\n'
wrap={'justif':justif}
labels={'justif':['JUSTIF','Justif and Recursion integer and string cells / CPython WASI']}
negative=('.0="bad','unterminated')
def register(reg):
 reg('justif','python',['-B','/tools/spire48613b/justif.py'],[
 ('.0=6,.0*7,!.0','42\n'),
 ('~1?.0=65,=2:~2?+.0=68?>.0,.0+1,=2:0:0','ABC'),
 ('.0="cat",>.0!2,>.0!1,>.0!0','tac'),
 (justif('[hi]\n"a"'),'[hi]\n"a"')
 ],'github.com/p-nand-q/justif/tree/33bbca318c0213d1c7415f9212a47793be957a76')

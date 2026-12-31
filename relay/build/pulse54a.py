import re
def encode(s):
 assert s.isascii()
 d=min('~@^|#%!?:',key=s.count)
 body=[]
 for chunk in re.split('(['+re.escape(d)+r'\x00-\x1f\x7f])',s):
  if not chunk:continue
  if len(chunk)==1 and (chunk==d or not chunk.isprintable()):body.append('ri'+str(ord(chunk))+'ibep')
  else:body.append('rs'+d+chunk+d+'ep')
 return '~GATE\n/'+''.join(body)+'~ha\n'
wrap={'backrooms':encode}
labels={'backrooms':['Backrooms','Single horizontal GATE hallway subset / CPython WASI']}
def room(code):return '~GATE\n/'+code+'~ha\n'
t="abc\\d\"x\nmore\t\n"
controls=[(room('ri6ri7ime'),'42'),(room('ri65ibdepe'),'AA'),(room('ri14k2pri4s2ise'),'-10'),(room('ri3ri0iders!abc!ile'),'None3'),(encode(t),t)]
negative='~GATE\n/rs"open~ha\n'
def register(reg):
 reg('backrooms','python',['-B','/tools/pulse54a/backrooms.py'],controls,'esolangs.org/w/index.php?title=Backrooms&oldid=127524')

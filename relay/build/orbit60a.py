import re
def ps(s):
 out=['AFAIK, IO']
 for token in re.split(r'(["\\])',s):
  if token in ('"','\\'):
   a,b=divmod(ord(token),10)
   out.append('printascii (e.g.:'+','.join(['lmao']*a+['lol']*b)+')')
  elif token:out.append('ASAP "'+token.replace('\n',r'\n').replace('\t',r'\t')+'"')
 return '\n'.join(out)+'\n'
wrap={'postscriptum':ps}
labels={'postscriptum':['PostScriptum','Independent PostScriptum integer and IO subset / Python WASI']}
def register(reg):
 reg('postscriptum','python',['-B','/tools/orbit60a/run.py'],[('pls x\npls y\ny, a.k.a x\nx (i.e.: lmao)\nASAP y\n','10'),('ASAP (e.g.:lmao,opposite lol,mul lmao lmao)\n','109'),('ASAP (e.g.:)\nQ.E.D.\nASAP lol\n','0'),(ps('a"b\\n\nt\n'),'a"b\\n\nt\n')],'esolangs.org/w/index.php?title=PostScriptum&oldid=137917')

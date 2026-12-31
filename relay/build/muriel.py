"""Based on catseye/Muriel d6a23fb65d94950acce5a81b37fe19756a507152.
Integer numeric conversion, EOF for interactive input, source on stdin.
"""
def wrap(s):
 assert '\r' not in s and not s.endswith('\\')
 return '."'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
def register(reg):
 reg('muriel','python',['-B','/tools/muriel.py'],[('a:6*7;.$a','42'),('A:"Hello";.%A,1,4','ell')],'github.com/catseye/Muriel')

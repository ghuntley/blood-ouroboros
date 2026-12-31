from json import dumps
from goteamgm import xq as q
from goteaml import line
def xq(s):
 return q(s).replace('$',chr(92)+'036')
def starscript(s):
 assert '$' not in s
 return 'return '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'starscript':starscript}
labels={'starscript':['StarScript','star-commander-online/starscript-core']}
def register(reg):
 reg('starscript','goteamgpstarscript',[],[('a = 6\nreturn $a * 7\n','42\n'),('x = 0\nwhile $x < 4 do\n x = $x + 1\nend\nreturn $x\n','4\n'),(starscript('a"b\nc\n'),'a"b\nc\n')],'github.com/star-commander-online/starscript-core')

# SPDX-License-Identifier: MIT
def versert(s):
 assert s.endswith('\n') and s.isascii() and '\n' not in s[:-1] and '\r' not in s
 sentinel=next(i for i in range(33,127) if chr(i) not in s+'0123456789abcdefX')
 test='9'+'-'*(sentinel//9)+(str(sentinel%9)+'-' if sentinel%9 else '')
 top=chr(92)+'3~0|0*#/{'+test+'#'+chr(92)+'2~5*~.@'
 left=top.index('/')
 right=top.rindex(chr(92))
 bottom=' '*left+chr(92)+'|1*0.~{'.ljust(right-left-1)+'/'
 return chr(92)+'\n'+top+'\n'+bottom+'\n'+s[:-1]+chr(sentinel)+'\n'
wrap={'versert':versert}
labels={'versert':['Versert','Ouroboros Versert, C/WASI']}
def register(reg):
 reg('versert','versert25',[],[('6~7*~:@','42'),('6~6*}2*~.{+7-~.@','He'),(versert('hello!\n'),'hello!\n')],'esolangs.org/w/index.php?title=Versert&oldid=86286')

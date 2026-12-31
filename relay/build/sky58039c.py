# SPDX-License-Identifier: 0BSD
D='__INSERT_TABLE__'
AB='0123456789abcdefX'
program={i:'=+'+str(i)+';$+;' for i in range(128)}
def table(d):return d.translate(program)
prefix='//134217728,1\n'
class Program(str):pass
def emit(t):
 assert t.isascii()
 r=Program(prefix+D.join(table(x) for x in t.split(D))+'~\n')
 r.raw=t
 return r
def host(t):
 def literal(s):return "#q'"+s.replace("'","''")+"'"
 tab=' '.join(literal(c)+' '+literal(program[ord(c)]) for c in sorted(set(t.raw+AB)))
 return ('(import (lua string))\n(define tab {'+tab+'})\n(define s (lua-string-gsub '+literal(t.raw)+" #q'.' tab))\n"
   '(display '+literal(prefix)+')\n(display s)\n(display '+literal('~\n')+')\n')
hosts={'lal':host}
wrap={'roundsky39':emit}
labels={'roundsky39':['RoundAbout','Stack, arithmetic, traversal, map dimensions and character I/O subset / C WASI']}
cases={'roundsky39':[('//18,1\n=+6+7;%*;$+;~','*'),('//20,1\n=+65:;$++;~','AA'),('//20,1\n=+69+3;%-;$+;~','B'),('//14,2\nv\n>=+67;$+;~','C')]}
negative={'roundsky39':'//4,1\n%+;~'}
def register(reg):
 reg('roundsky39','sky58039c',['roundsky39'],cases['roundsky39'],'esolangs.org/w/index.php?title=RoundAbout&oldid=103675')

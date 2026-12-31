import re
def modulous(s):
 assert s.isascii() and chr(0) not in s
 parts=['[PSH INT 0]']
 for t in reversed(re.findall(r'[^"\]\r\n]+|["\]\r\n]',s)):
  parts.append('[PSH INT '+str(ord(t))+']' if len(t)==1 else '[PSH STR "'+t+'"]')
 return ''.join(parts)+'[PRT STR][JMP B 1 NIF 0][END]\n'
wrap={'modulous':modulous}
labels={'modulous':['Modulous','Modulous deterministic stack subset on QuickJS']}
def register(reg):
 reg('modulous','qjs',['--std','--script','/tools/comet48c.js'],[
 ('[PSH INT 39][ADD 3][PRT INT]','42'),
 ('[PSH INT 2][PSH VAR1][SUB 1][PRT VAR1 INT][PRT INT]','21'),
 (modulous('A]"\n'),'A]"\n')],'esolangs.org/w/index.php?title=Modulous&oldid=205841')
negative='[SUB 1]'

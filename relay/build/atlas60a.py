def golf(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in ' \n\r') and s[:-1]!='ACC'
 return 'PUSH '+s[:-1]+' PRINT\n'
def tight(s):
 from pymmp58 import physica
 return physica(s).replace(' ',r'\x20')
wrap={'golfscratch':golf}
labels={'golfscratch':['GolfScratch','Independent GolfScratch interpreter / Python WASI']}
def register(reg):
 reg('golfscratch','python',['-B','/tools/atlas60a/run.py'],[('PUSH 11 CH. POP PUSH 31 CH. PUSH ACC PRINT\n','42\n'),('PUSH yes IF yes 9 7 PUSH no PRINT\n','yes\n'),('PUSH No GOTO 7 PUSH Bye PRINT\n','No\n'),(golf('a"b\\d\n'),'a"b\\d\n')],'esolangs.org/w/index.php?title=GolfScratch&oldid=191837')

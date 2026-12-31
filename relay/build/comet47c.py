import re
def clarion(s):
 assert s.isascii()
 t=re.sub(r"['<{\n\r\t]",lambda m:'<'+str(ord(m[0]))+'>',s)
 return "  PROGRAM\n  MAP\n  END\n  CODE\n  MESSAGE('"+t+"')\n  RETURN\n"
wrap={'clarion':clarion}
labels={'clarion':['Clarion','Independent procedural Clarion subset / CPython WASI']}
def register(reg):
 def p(d,c):return '  PROGRAM\n  MAP\n  END\n'+d+'\n  CODE\n'+c+'\n  RETURN\n'
 reg('clarion','python',['-B','/tools/comet47c/clarion.py'],[
 (p('answer LONG','  answer = 6 * 7\n  MESSAGE(answer)'),'42'),
 (p("s CSTRING(32)","  s = 'ab'\n  MESSAGE(UPPER(s) & '<33>')"),'AB!'),
 (p('i LONG','  LOOP i = 1 TO 3\n  MESSAGE(i)\n  END'),'123'),
 (clarion("abc'def\n{<"),"abc'def\n{<")],'rosettacode.org/wiki/Category:Clarion')

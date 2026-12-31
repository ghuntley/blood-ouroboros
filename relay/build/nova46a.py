import re
def m68(s):
 assert s.isascii() and '\0' not in s
 parts=re.findall(r"[^'\r\n]+|['\r\n]",s)
 data=','.join(str(ord(p)) if p in ("'",'\r','\n') else "'"+p+"'" for p in parts)
 return ' ORG $1000\nSTART:\n LEA MSG,A1\n MOVE.B #14,D0\n TRAP #15\n SIMHALT\nMSG: DC.B '+data+',0\n END START\n'
wrap={'m680x0':m68}
labels={'m680x0':['M680x0','Independent Motorola 68000 integer and EASy68K trap subset / CPython WASI']}
controls=[(' MOVEQ #6,D1\n MULU.W #7,D1\n MOVEQ #3,D0\n TRAP #15\n SIMHALT\n','42'),(' MOVEQ #3,D2\n MOVEQ #65,D1\n MOVEQ #6,D0\nLOOP: TRAP #15\n ADDQ.B #1,D1\n SUBQ.W #1,D2\n BNE LOOP\n SIMHALT\n','ABC'),(' MOVE.L #$10001,D1\n MOVE.B #7,D1\n MOVEQ #3,D0\n TRAP #15\n SIMHALT\n','65543'),(m68("q'\nZ"),"q'\nZ")]
negative=' MOVEQ #1,D8\n SIMHALT\n'
def register(reg):
 reg('m680x0','python',['-B','/tools/nova46a.py'],controls,'rosettacode.org/wiki/Category:M680x0')

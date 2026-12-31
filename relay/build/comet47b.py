import re
def qlsb(s):
 pieces=['CHR$('+str(ord(p))+')' if p[0] in "'\n\r" else "'"+p+"'" for p in re.findall(r"[^'\n\r]+|.",s,re.S)]
 return '100 PRINT '+('&'.join(pieces) or "''")+';\n'
wrap={'qlsb':qlsb}
labels={'qlsb':['QL SuperBASIC','Independent Sinclair QL SuperBASIC subset / CPython WASI']}
def register(reg):
 reg('qlsb','python',['-B','/tools/comet47b/ql.py'],[
 ('100 LET word$="Q"\n110 PRINT word$&CHR$(76);','QL'),
 ('100 FOR i=1 TO 3\n110 PRINT CHR$(64+i);\n120 END FOR i','ABC'),
 ('10 LET x%=6*7\n20 PRINT CHR$(x%)','*\n'),
 (qlsb("a'b\nc\\d"),"a'b\nc\\d")],'rosettacode.org/wiki/Category:QL_SuperBASIC')

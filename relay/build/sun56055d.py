# SPDX-License-Identifier: 0BSD
def emit(s):
 assert '"' not in s and '\r' not in s
 return ''.join(('Vplay '+line.rstrip('\n')+'\n' if line!='\n' else '')+('bl\n' if line.endswith('\n') else '') for line in s.splitlines(True))+'trap\n'
wrap={'esomix55':emit}
labels={'esomix55':['Mihaieso esomixup','Line commands, output and nested tape loops / CPython WASI']}
negative='Y\nCalculator\n'
def register(reg):
 reg('esomix55','python',['-B','/tools/sun56055d/main.py'],[
 ('Vplay Hello\nbl\ntrap\nH','Hello\n'),
 ('Y\n'*5+'Calculator\n1\n'+'Yoshi\n'*13+'2\nC\nReversi\n1\n还\n','A'),
 ('"left">\nNew Line right\n','leftright'),
 ('Calculator\nH\nReversi\nBad command or file name','Bad command or file name')],'esolangs.org/wiki/Mihaieso_esomixup')

# SPDX-License-Identifier: 0BSD
D='__INSERT_TABLE__'
def dynamic(s):return s.translate({n:'PSH '+str(n)+'\nOUT\n' for n in range(128)})
class Source(str):pass
def emit(s):
 assert s.isascii()
 t=Source(D.join(map(dynamic,s.split(D)))+'HLT')
 t.orig=s
 return t
wrap={'dequeasm55':emit}
labels={'dequeasm55':['Dequeasm','Bidirectional deque stack, arithmetic, branches and output / CPython WASI']}
negative='PSH 1\nADD'
def register(reg):reg('dequeasm55','python',['-B','/tools/spr52055e/main.py'],[('PSH 60, 5\nADD\nOUT','A'),('PSH 33\nDUP\nMUL\nPSH 1023\nSUB\nOUT','B'),('PSH 98\n~PSH 97\n~OUT\nOUT','ab'),('PSH end\nJMP\nOUT\nend:\nPSH 67\nOUT\nHLT','C')],'esolangs.org/wiki/Dequeasm')

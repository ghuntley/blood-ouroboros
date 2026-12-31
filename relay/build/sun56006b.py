import arc53848a as old
def fp(s):return old.fp(s)[:-1]
def emit(s):
 assert s.startswith('1') and s.replace(old.D,'').isdecimal()
 return 'SHOW $000'+s+'\n'
def table(d,k):return old.table(d,'fp48')
wrap={'jumpback06':emit}
labels={'jumpback06':['Jumpback','Integer assembly, indirect memory, backward jumps and two stacks / QuickJS']}
def register(reg):
 reg('jumpback06','qjs',['--std','--script','/tools/sun56006b.js'],[
 ('MOV #0, 3\nLBL\nSHOW #0\nSUB #0, 1\nJNE #0, 0','321'),
 ('MOV #0,1\nMOV @0,$36\nADD #1,6\nSHOW #1','42'),
 ('PSH 11\nPOP #1\nNEG #1\nSHOW #1','-11'),
 ('MOV #1,7\nSUBEQ #1,2,2\nSHOW #1','5')
 ],'esolangs.org/wiki/Jumpback')
bad={'jumpback06':['POP #1','JNE 1,0','ADD 3,5','SHOW nope']}

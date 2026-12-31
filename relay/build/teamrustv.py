wrap={}
labels={'stackflow':['StackFlow','bangyen/esolangs']}
A='''Stack 1
-------

Initial contents: `x` `p`

Rules:

* `x`: halt
* `p`: push `'''
B='''` on 2; pop 1

Stack 2
-------

Initial contents: `x`

Rules:

* `x`: halt
* `'''
C='''`: halt'''
def emit(s):return A+s+B+s+C
def register(reg):
 reg('stackflow','python',['-B','/tools/esohost/main.py','stackflow'],[(emit('Example'),'Example\n'),(emit('A').replace('`x` `p`','`x` `p` `p`'),'A\nA\n')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/stackflow')

import re
sep='% --NEGATIVE--: --NEGATIVE--\n'
def emit(s):
 assert s.isascii() and '\0' not in s and '% --NEGATIVE--: --NEGATIVE--' not in s
 t=' '.join(str(ord(v)) if v in '"\n' else '"'+v+'"' for v in re.findall(r'[^"\n]+|["\n]',s))
 return ('/push ptr\n/call show\n/jump -1\nshow: /pop here\nagain: /push *here\n/exec letter\n/lit- 1 here\n/jump *here done\n/jump again\ndone: /ret\n'+sep+'text: '+t+' 0\nptr: text\nhere: 0\nletter: -1\n')
wrap={'oisc3':emit}
labels={'oisc3':['OISC:3','Three-word OISC assembler macros, negative memory and coprocessor subset / QuickJS']}
controls=[('/push x\n/push y\n/exec mul\n/exec number\n/ret\n'+sep+'x: 7\ny: 6\nmul: 12\nnumber: -2','42'),('/lit- 2 n\n/push n\n/exec number\n/ret\n'+sep+'n: 8\nnumber: -2','6'),(emit('yes"\nz'),'yes"\nz')]
def register(reg):reg('oisc3','qjs',['--std','--script','/tools/spire48601f.js'],controls,'esolangs.org/w/index.php?oldid=97746')

def program(s):
 return 'eof not now\n'+s+'\neof now\n'
def eoflang(s):
 assert s.endswith('\n') and '\r' not in s
 return program('eof think eof for eof i in eof 1 eof then\n'+''.join(' eof after eof says '+line+'\n' for line in s[:-1].split('\n'))+'eof ends this eof')
wrap={'eoflang':eoflang}
labels={'eoflang':['Eof','Original Eof counted-loop subset / Python WASI']}
tests=[(program('eof make eof create Fib as 7\neof says Fib + eof remember the last known eof value of eof Fib'),'14\n'),(program('eof make eof create i\neof think eof for eof i in eof 3 eof then\n eof after eof says here\neof ends this eof'),'here\nhere\nhere\n'),(program('eof think eof for eof i in eof 0 eof then\n eof says 7\neof ends this eof\neof says "done"'),'done\n')]
invalid=['eof says 5',program('eof ends this eof')]
def register(reg):
 reg('eoflang','python',['-B','/tools/comet27b/eoflang.py'],tests,'esolangs.org/w/index.php?title=Eof&oldid=78456')

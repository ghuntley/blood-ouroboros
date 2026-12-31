import json
def program(q,initial,threads,cleanup=''):
 return '@Relay\n__QUANTUM__: '+str(q)+'\n__THREAD__: '+str(len(threads))+'\n@predefined functions\n@initialize\n'+initial+'\n@main\n'+''.join('->'+chr(i+65)+': {\n'+body+'\n}\n' for i,body in enumerate(threads))+'@cleanup\n'+cleanup+'\n'
def multiscript(s):
 assert s.isascii() and '\0' not in s
 return program(1,'let message = '+json.dumps(s),['print message\nend'])
wrap={'multiscript':multiscript}
labels={'multiscript':['MultiScript','Local round-robin MultiScript interpreter / CPython WASI']}
def register(reg):
 reg('multiscript','python',['-B','/tools/atlas35e/threads.py'],[
  (program(1,'',['print "A"\nprint "C"','print "B"\nprint "D"']),'ABCD'),
  (program(2,'',['print "A"\nprint "C"','print "B"\nprint "D"']),'ACBD'),
  (program(1,'let x = 1',['lock x\npass\nlet x = x + 4\nunlock x','let x = x + 10\nprint x'],'print x'),'1515'),
  (program(5,'let x = 2',['print x\nhalt\nprint x','let x = x * 6\nend\nprint 0']),'212'),
  (program(2,'let x = 3',['while(x){\nprint x\nlet x = x - 1\n}\nend'],'print x'),'3210'),
  (multiscript('Hi!\n"quoted"'),'Hi!\n"quoted"')], 'esolangs.org/w/index.php?title=MultiScript&oldid=168697')
bad=[program(0,'',['pass']),program(2,'let x = 1',['unlock x']),program(1,'let a = 0\nlet b = 0',['lock a\nlock b','lock b\nlock a'])]

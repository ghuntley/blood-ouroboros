def emit(s):
 assert '"' not in s and '\r' not in s
 out=['install "silence"','silence','install "show"','install "newline"']
 for i,line in enumerate(s.split('\n')):
  if i:out.append('newline')
  if line:out.append('show "'+line+'"')
 return '\n'.join(out)+'\n'
wrap={'hakerscript':emit}
labels={'hakerscript':['HakerScript','Independent local package-language interpreter / QuickJS']}
def register(reg):
 reg('hakerscript','qjs',['--std','--script','/tools/nova06c.js'],[
 ('install "show"\nshow "Hello world!"','Hello world!'),
 ('install "show"\ninstall "negate"\nshow negate 42','-42'),
 ('install "show"\ninstall "bruteforce"\ninstall "sum"\ninstall "ping"\nbruteforce 0.0.0.0 30\nshow sum 12\nshow ping 0.0.0.0','4230'),
 ('install "check"\ninstall "show"\ncheck 1\nshow 9\nshow 8\nshow 7','7'),
 ('install "show"\ninstall "goto"\ngoto 5\nshow 9\nshow 6','6'),
 ('install "turtlejam"\ninstall "show"\nturtlejam\nshow turtleturtle\nshow noturtle','20'),
 (emit('line 1\n\nline 3\n'),'line 1\n\nline 3\n')
 ],'esolangs.org/w/index.php?title=HakerScript&oldid=85516')
bad=[b'show 5',b'install "show"\nuninstall "show"\nshow 5',b'install "turtlejam"\ninstall "show"\nturtlejam\nshow 1']

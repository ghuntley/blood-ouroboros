def main(body):
 return 'FUNC Main() int\n'+body+'\nRETURN 0\n}\n'
def zimbu(s):
 assert '"\'\'' not in s
 return main("IO.write(''\""+s+"\"'')")
wrap={'zimbu':zimbu}
labels={'zimbu':['Zimbu','Original Main, FOR and IO subset / WASI Python']}
def register(reg):
 reg('zimbu','python',['-B','/tools/pulse55b/run.py'],[
 (main('FOR i IN 1 TO 4\nIO.write(i * 2)\n}'),'2468'),
 (main('FOR i IN 4 UNTIL 1 STEP -1\nIO.print("n=" .. i)\n}'),'n=4\nn=3\nn=2\n'),
 (main('int x = 6\nx = x * 7\nIO.print(x)'),'42\n'),
 (zimbu('first\nnext\\x"'),'first\nnext\\x"')],'www.moolenaar.net/z/zimbu/spec/zimbu.html')

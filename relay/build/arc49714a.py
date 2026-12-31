def emit(s):
 assert '"' not in s
 return 'O!\n"'+s+'"\n'
controls=[('+O!\n12\n30','42'),('M?O!\n"yes"\n4\n4','yes'),('&oOO!\n"first"\n"x"','firstfirstx'),(emit('A\nB'),'A\nB')]
negative='O!\n"broken'
labels={'brgt14':['Br greater than','Independent subset interpreter / CPython WASI']}
wrap={'brgt14':emit}
def register(reg):reg('brgt14','python',['-B','/tools/arc49714a/main.py'],controls,'esolangs.org/w/index.php?title=Br_greater_than&oldid=167879')

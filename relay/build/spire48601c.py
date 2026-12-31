def emit(s):
 assert s.isascii()
 return "s0'"+s.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')+"'os0\n"
wrap={'surtic':emit}
labels={'surtic':['Surtic','Independent indexed cells, strings, counted loops / CPython WASI']}
controls=[('C1+++++FC1[C0+++]NOC0','15'),("s1'ab's2'cd'ks1:s2lc0:s1os1noc0",'abcd4'),("s1'xyz'c1+gc2:s1(c1)oc2",'y'),(emit("a\\'b\n"),"a\\'b\n")]
def register(reg):reg('surtic','python',['-B','/tools/spire48601c.py'],controls,'esolangs.org/w/index.php?oldid=80803')

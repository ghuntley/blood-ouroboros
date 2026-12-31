def pop11(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')
 return "define emit(x); pr(x); pr(newline); enddefine; emit('"+t+"');\n"
wrap={'pop11':pop11}
labels={'pop11':['Pop11','Original Pop-11 stack and procedure subset / Python WASI']}
controls=[('define times(x,y); x*y; enddefine; vars a; times(6,7) -> a; pr(a); pr(newline);\n','42\n'),('vars v; 12; 4; -> v; pr(v+3); cucharout(33);\n','7!'),(pop11("a'b\\c\nd\n"),"a'b\\c\nd\n")]
def register(reg):
 reg('pop11','python',['-B','/tools/atlas59b/run.py'],controls,'www.cs.bham.ac.uk/research/projects/poplog/fixed/primer.pdf')

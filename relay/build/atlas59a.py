def dtrace(s):
 assert s.endswith('\n')
 f=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('%','%%').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
 return 'BEGIN { this->lf = 10; printf("'+f+'%c", this->lf); exit(0); }\n'
wrap={'dtrace':dtrace}
labels={'dtrace':['DTrace','Original DTrace D BEGIN interpreter / Python WASI']}
controls=[('BEGIN { this->a=6; printf("%d\\n", this->a*7); exit(0); }\n','42\n'),('BEGIN { count = 2 + 3 * 4; } BEGIN { printf("%x %d",count,count>10); }\n','e 1'),(dtrace('MiX %d "AB"\\\nnext\n'),'MiX %d "AB"\\\nnext\n')]
def register(reg):
 reg('dtrace','python',['-B','/tools/atlas59a/run.py'],controls,'docs.oracle.com/en/operating-systems/oracle-linux/dtrace-guide/dtrace-ref-AboutDTrace.html')

def sawitscript(s):
 assert s.endswith('\n') and '"' not in s
 return 'panen ("'+s[:-1]+'")\n'
wrap={'sawitscript':sawitscript}
labels={'sawitscript':['SawitScript','Chrstphrss/SawitScript']}
def register(reg):
 reg('sawitscript','python',['-B','/tools/goteampyqtj/sawitscript.py'],[('tanam n = 6\npanen n * 7','42\n'),('panen "abc" + "def"','abcdef\n'),(sawitscript("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/Chrstphrss/SawitScript')
def octave(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"',r'\042').replace("'",r'\047').replace('\n',r'\012').replace('\r',r'\015').replace('\t',r'\011').replace('%','%%')
 return "disp(sprintf('"+t+"'));\n"
wrap['octave']=octave

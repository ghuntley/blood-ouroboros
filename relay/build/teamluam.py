import json
def prefixell(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False).replace('{','\\123').replace('}','\\125')+'\n'
def velocs(s):
 assert s.endswith('\n') and '{' not in s and '}' not in s
 return 'extend IO\nprint {'+s[:-1]+'}\n'
def lal(s):
 return "(display #q'"+s.replace("'","''")+"')\n"
wrap={'velocs':velocs,'prefixell':prefixell,'lal':lal}
labels={'velocs':['Velo','catseye/Velo'],'prefixell':['Prefixell','TBApknoob12MC/prefixell'],'lal':['LAL','allea/lal']}
def register(reg):
 for n,a,b in [
 ('velocs',('IO.print ({foo}.concat {bar})','foobar\n'),('if ({X}.equals {Y}), {IO.print {Yes}}, {IO.print {No}}','No\n')),
 ('prefixell',('print (* 6 7)','42\n'),('print (++ "a" "b")','ab\n')),
 ('lal',('(display (* 6 7))','42'),('(display (if #t "a" "b"))','a'))]:
  reg(n,'lua',['/tools/teamluam/'+n+'.lua'],[a,b,(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])

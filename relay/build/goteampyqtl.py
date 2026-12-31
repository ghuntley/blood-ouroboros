def literal(s):
 assert s.endswith('\n')
 return '"'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t')+'"'
def sayra(s): return 'print '+literal(s)+'\n'
def tinyarya(s):return 'print('+literal(s)+')\n'
wrap={'sayra':sayra,'tinyarya':tinyarya}
labels={'sayra':['Sayra','v01dst/sayra'],'tinyarya':['tiny-lang (Arya Sheth)','AryaSheth100/tiny-lang']}
def register(reg):
 for n,f,t in [('sayra','sayrarun',[('fn twice(n) { return n*2 } print twice(21)','42\n'),('print 2 + 3 * 4','14\n')]),('tinyarya','tinyrun',[('let n = {x: 6, y: 7} print(n["x"] * n["y"])','42\n'),('let f = fn(n) { return n + 5 } print(f(8))','13\n')])]:
  reg(n,'python',['-B','/tools/goteampyqtl/'+f+'.py'],t+[(wrap[n]('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/'+labels[n][1])

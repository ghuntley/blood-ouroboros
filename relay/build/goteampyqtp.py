def scotch(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1] and '//n' not in s
 return 'out("'+s[:-1]+'")\n'
def stackcell(s):
 assert s.endswith('\n')
 def body(t):return t.encode('unicode_escape').decode().replace('"',r'\x22').replace("'",r'\x27').replace('/',r'\x2f')
 return "'"+body(s[:-1])+"' outln\n"
wrap={'scotch':scotch,'stackcell':stackcell}
labels={'scotch':['Scotch','Icelys/Scotch-Language'],'stackcell':['Stackscript','justanothercell/stackscript']}
def register(reg):
 for n,t in [('scotch',[('out(mul(6 7))','42\n'),('out(add(3 14))','17\n'),(scotch("a'b\\d\n"),"a'b\\d\n")]),('stackcell',[('6 7 * outln','42\n'),('5 dup + outln','10\n'),(stackcell('a"b\nc\\d\n'),'a"b\nc\\d\n')])]:
  reg(n,'python',['-B','/tools/goteampyqtp/'+n+'.py'],t,'github.com/'+labels[n][1])

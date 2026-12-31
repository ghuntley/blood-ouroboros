import json,re
io='import "stdlib/io/std"\n'
def edina(s):
 return io+json.dumps(s,ensure_ascii=False).replace('#',r'\#')+' :std.print_out\n'
def mawp(s):
 return ''.join(str(ord(x))+';' if x in ('"', '\n') else '"'+x+'":' for x in re.findall('[^"\n]+|["\n]',s))+'\n'
wrap={'edina':edina,'mawp':mawp}
tests={
'edina':[(io+'rt emit 1 :std.print_out end\n 6 11 * .emit','B'),(io+'3 while "ha" :std.print_out 1 swap - end','hahaha')],
'mawp':[('12=M M M+ :','24'),('"ha"3*:33;','hahaha!')]}
labels={'edina':['Edina','Edina stack and std.io subset / QuickJS'],'mawp':['MAWP','MAWP 2.0 stack subset / QuickJS']}
def register(reg):
 for n,ref in [('edina','github.com/cerus/edina'),('mawp','esolangs.org/wiki/MAWP')]:
  reg(n,'qjs',['--std','--script','/tools/atlas29a-'+n+'.js'],tests[n],ref)

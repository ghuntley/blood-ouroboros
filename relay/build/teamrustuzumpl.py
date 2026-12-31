def umpl(s):
 trailing=s.endswith("\n")
 return '(`'+(s[:-1] if trailing else s).replace('\\','\\\\').replace('`','\\`').replace('\n','\\n')+'`)>'+('' if trailing else '>')
wrap={'umpl':umpl}
labels={'umpl':['UMPL','mendelsshop/umpl']}
def register(reg):
 reg('umpl','teamrustuzumpl',[],[('((multiply 6 7))>','42\n'),('create num with 3\n((multiply num 7))>','21\n'),('(`hello`)>>','hello')],'github.com/mendelsshop/umpl')

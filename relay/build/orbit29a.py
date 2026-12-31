def derpscrp(s):
 assert '&' not in s
 return '&'+s+'&\n'
def compaline(s):
 assert s.endswith('\n') and s.count('\n')==1
 return 'Watch information\ninformation.upload('+s[:-1]+')\n'
wrap={'derpscrp':derpscrp,'compaline':compaline}
labels={'derpscrp':['DerpScrp','Final console interpreter / QuickJS'],'compaline':['Compaline','Number, information and archive subset / QuickJS']}
pre='Watch information\nWatch number\n'
tests={'derpscrp':[('&c0a0t&>A>0>','cat'),('+&B&+=B=ab==A=xy=','xyab'),('&abcabc&<A<ab<','abab')],
 'compaline':[(pre+'number.product(3, 4)\nif 12 is recovered: information.upload(dozen)','dozen\n'),(pre+'number.factorial(4)\nif 25 is recovered: information.upload(no)\nlost: information.upload(ok)','ok\n'),(pre+'number.sum(3,2)\nif 5 is recovered: archive rock\ncomparison_1(download archive)\ninformation.upload(comparison_1)','rock\n')]}
def register(reg):
 for n,(name,_) in labels.items():reg(n,'qjs',['--std','--script','/tools/orbit29a-'+n+'.js'],tests[n],'esolangs.org/wiki/'+name)

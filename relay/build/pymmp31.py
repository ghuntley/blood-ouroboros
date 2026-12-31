def reqexpr(s):
 from teamrustbl import reqexpr as emit
 return emit(s).replace(" ","\t")
def prolang(s):
 assert s.endswith('\n') and not set(s[:-1]).intersection(' "\n')
 return 'push '+s[:-1]+' print\n'
wrap={'prolang':prolang}
labels={'prolang':['Prolang','NazgoooAtanasov/prolang']}
def register(reg):
 reg('prolang','python',['-B','/tools/pymmp31/run.py'],[('push 35 push 7 + print\n','42\n'),('push 2f push 3f + print\n','5.0\n'),(prolang("a'b\\n\n"),"a'b\\n\n")],'github.com/NazgoooAtanasov/prolang')

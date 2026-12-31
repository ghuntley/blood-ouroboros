from json import dumps
def orc(s):
 return dumps(s,ensure_ascii=False)+' >x> Print(x)\n'
wrap={'orc':orc}
labels={'orc':['Orc','Orc publication and combinator subset / CPython WASI']}
def register(reg):
 reg('orc','python',['-B','/tools/orbit31a.py'],[('6 >x> Println(x * 7)','42\n'),('(stop ; 5) >n> Print(n + 3)','8'),('(2 | 2) >v> Print(v * v)','44')],'orc.csres.utexas.edu/documentation/html/refmanual/ref.combinators.sequential.html')

from json import dumps
def pyon(s):
 assert s.endswith('\n')
 body=dumps(s[:-1],ensure_ascii=False)[1:-1].replace(chr(92)+'"',r'\x22').replace("'",r'\x27').replace('$',r'\x24')
 return "print('"+body+"'\n"
def commercial(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return '"'+s[:-1]+'" - Satisfied Consumer of A\nA has been selling out worldwide!\n'
wrap={'commercial':commercial,'pyon':pyon}
labels={'commercial':['Commercial','Poolala language / original Python interpreter'],'pyon':['Pyon','alexander-liao/pyon Python extension']}
rows=[('commercial','esolangs.org/wiki/Commercial', [('x now 40 dollars off!\ny now 2 dollars off!\nx: made by the makers of y\nx has been selling out worldwide!','42\n'),('"B" - Satisfied Consumer of x\ny now 1 dollar off!\nx has shown much more positive feedback than other products, like y\nx has been selling out worldwide!','A\n')],'unknown has been selling out worldwide!'),('pyon','github.com/alexander-liao/pyon/tree/3647b264a0cc0da78626b47a5f627df7a90de5dc',[('print(@*(6,7\n','42\n'),('print([1)\n','[1]\n')],'print(1+\n')]
def args(n):
 return ['-B','/tools/lanefourteen/'+n+'.py']+([r'\input'] if n=='pyon' else [])
def register(reg):
 for n,url,tests,neg in rows:reg(n,'python',args(n),tests,url)

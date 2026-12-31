from json import dumps
def lekh(s):
 assert s.endswith('\n')
 return 'say '+dumps(s[:-1],ensure_ascii=False).replace('{','\\{').replace('}','\\}')+'\n'
wrap={'lekh':lekh}
labels={'lekh':['Lekh','sushant-kataria/Lekh']}
def register(reg):
 reg('lekh','python',['-B','/tools/pyilaj/run.py'],[('let n be 6\nsay n * 7\n','42\n'),(lekh('MiX {Ed}\nTest\n'),'MiX {Ed}\nTest\n')],'github.com/sushant-kataria/Lekh')

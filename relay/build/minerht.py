def rht(s):
 assert s.endswith('\n') and '"' not in s
 return 'say"'+s[:-1]+'"\n'
wrap={'rht':rht}
labels={'rht':['ReachHumanaT','r7105/.RHT']}
def register(reg):
 reg('rht','python',['-B','/tools/minerht/run.py'],[('let x be 7\nsay x * 6','42\n'),('let n be 3\nsay "n=" + n','n=3\n'),(rht('seven\n'),'seven\n')],'github.com/r7105/.RHT/tree/e8028cd666e1bad4fcbd55947db1c14d3c8f6813')
def latte(s):
 from teamluad import latte as std
 return std(s).replace(chr(92)+'"',chr(92)+'034')

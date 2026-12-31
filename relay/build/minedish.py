def dishscript(s):
 assert s.endswith('\n') and '"' not in s and '#' not in s
 assert all(s[:-1].split('\n'))
 return ''.join('LOG "'+x+'"\n' for x in s[:-1].split('\n'))
wrap={'dishscript':dishscript}
labels={'dishscript':['DiSHScript','LDevs-Team/DiSHScript']}
def register(reg):
 reg('dishscript','python',['-B','/tools/minedish/run.py'],[('DECLARE int x 37\nINCREMENT x 5\nLOG x\n','42\n'),('SET ok "test"\nLOG ok\n','test\n'),(dishscript('a\\q\nπ\n'),'a\\q\nπ\n')],'github.com/LDevs-Team/DiSHScript/tree/cbccef7418a579f1a065614d9dc0c31aa7ac3f15')

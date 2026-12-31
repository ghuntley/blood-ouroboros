def waspfal(s):
 assert s.endswith('\n')
 return 'word q;q=char(34);give("'+s[:-1].replace('"','" + q + "')+'");\n'
wrap={'waspfal':waspfal}
labels={'waspfal':['WASP (Falcorner)','Falcorner/language-interpreter']}
def register(reg):
 reg('waspfal','python',['-B','/tools/pyilan/run.py'],[('int n=6;give(n*7);','42\n'),(waspfal('MiX "Ed"\nTest\n'),'MiX "Ed"\nTest\n')],'github.com/Falcorner/language-interpreter')

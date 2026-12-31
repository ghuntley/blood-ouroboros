def leksika(s):
 assert s.endswith('\n') and s[:-1].strip()==s[:-1] and 'конец речи' not in s.lower()
 return 'сказать речь '+s[:-1].replace('(','((').replace(')','))')+' конец речи.\n'
wrap={'leksika':leksika}
labels={'leksika':['Leksika','zmlsaggg/Leksika via PyPI 0.4.1']}
def register(reg):
 reg('leksika','python',['-B','/tools/pyilay/run.py'],[('сказать шесть умножить на семь.\n','42\n'),(leksika('MiX "Ed" (x)\n'),'MiX "Ed" (x)\n')],'pypi.org/project/leksika/0.4.1/')

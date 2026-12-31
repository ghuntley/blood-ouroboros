from json import dumps
def kovaphon(s):
 assert s.endswith('\n')
 return 'emit('+dumps(s[:-1],ensure_ascii=False).replace('{','\\{')+')\n'
wrap={'kovaphon':kovaphon}
labels={'kovaphon':['KOVA (phonmasverical)','phonmasverical/KOVA']}
def register(reg):
 reg('kovaphon','python',['-B','/tools/pyilah/run.py'],[('grab n = 6\nemit("{n * 7}")\n','42\n'),(kovaphon('MiX {Ed}\nTest\n'),'MiX {Ed}\nTest\n')],'github.com/phonmasverical/KOVA')

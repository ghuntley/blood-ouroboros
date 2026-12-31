def llol(s):
 assert s.endswith('\n')
 return '始于 1.3\n有物名文者，"'+s[:-1].replace('\\','\\\\').replace('"',r'\Q').replace('\n',r'\n').replace('\t',r'\t')+'"也\n书 文\n止\n'
wrap={'llolcode':llol}
labels={'llolcode':['欢声笑语','Independent LLOLCODE arithmetic and control subset / Python WASI']}
negative='始于 1.3\n书 未定义\n止\n'
def register(reg):
 reg('llolcode','python',['-B','/tools/comet53c/run.py'],[('始于 1.3\n有物名甲者，六也\n甲者，甲乘七也\n书 甲\n止','42\n'),('始于 1.3\n复为之三次:\n书 "好"于一行\n云云\n止','好好好'),('始于 1.3\n若三大于二为真者:\n书 （二加三）乘四\n云云\n止','20\n'),(llol('A "Q"\\n\nZ\n'),'A "Q"\\n\nZ\n')],'esolangs.org/w/index.php?title=%E6%AC%A2%E5%A3%B0%E7%AC%91%E8%AF%AD&oldid=167644')

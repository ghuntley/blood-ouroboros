import teamluaaf
def diabetesm(s):
 assert s.endswith('\n') and "'" not in s and '\n' not in s[:-1]
 text="print '"+s[:-1]+"'\n"
 if not isinstance(s,teamluaaf.Encoded):return text
 encoded=teamluaaf.Encoded(text)
 encoded.source=s.source
 return encoded

def nano(s):
 # Reuse CNano's own byte-to-Ni table and enclose the dynamic result.
 src=teamluaaf.nano(s)
 assert 'var i=0;' in src and 'io.printNewLine();' in src
 return src.replace('var i=0;',"""io.printString("print '");var i=0;""").replace('io.printNewLine();',"""io.printString("'");io.printNewLine();""")

wrap={'diabetesm':diabetesm,'cnano':nano}
labels={'diabetesm':['Diabetes mellitus','Original stack machine / CPython WASI']}
def register(reg):
 reg('diabetesm','python',['-B','/tools/atlas19a/main.py'],[
 ('push 4\nprint top\n','4\n'),
 ('push 2\npush 6\npush 3\nwhile top > frst (\nprint top\npop top\n)\nprint frst\n','3\n6\n2\n'),
 ('push 2\npush 7\nif top => 7 (\npop frst\nprint frst\n)\nhalt\nprint top\n','7\n'),
 (diabetesm('hi "there"\n'),'hi "there"\n')
 ],'esolangs.org/w/index.php?title=Diabetes_mellitus&oldid=200454')

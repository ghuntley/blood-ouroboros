from goteaml import line
def pyzed(s):
 t=line(s)
 assert '\n' not in t and t
 return 'print "'+t+'"\n'
def yeetscript(s):
 t=line(s)
 assert '"' not in t and ' '.join(t.split())==t and all(x not in t for x in ('giving','period','%%%REPLACE%%%')) and not {'slay','~~'}.intersection(t.split())
 if ' ' not in t:return "spillTea '"+t+"'\n"
 return 'spillTea "'+t+'"\n'
def gua(s):
 from pymuz9 import gua as original
 return original(s).replace(' s :=',';s :=').replace(' t :=',';t :=').replace(' t =',';t =').replace(' std::print',';std::print').replace(' ','')
wrap={'pyzed':pyzed,'yeetscript':yeetscript}
labels={'pyzed':['Zed','izxxr/zed-lang'],'yeetscript':['Z-ProgrammingLanguage (Yeetscript)','csirota97/Z-ProgrammingLanguage']}
def register(reg):
 reg('pyzed','python',['-B','/tools/pymuz16/zd.py'],[('let value = "abc"\nprint value\n','abc\n'),('let a = "a"\ndel a\nlet a = "b"\nprint a\n','b\n'),(pyzed('x"y\n'),'x"y\n')],'github.com/izxxr/zed-lang')
 reg('yeetscript','python',['-B','/tools/pymuz16/z/start.py'],[('based x stan 6\nspillTea x * 7\n','42\n'),('spillTea 7 + 2\n','9\n'),(yeetscript('Hello world\n'),'Hello world\n')],'github.com/csirota97/Z-ProgrammingLanguage')

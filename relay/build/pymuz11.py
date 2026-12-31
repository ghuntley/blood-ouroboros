from goteaml import line
def viper(s):
 assert '"' not in s
 return 'print "'+line(s)+'";\n'
def velox(s):
 assert '"' not in s and '\n' not in line(s)
 return 'yaz("'+line(s)+'")\n'
wrap={'pyviper':viper,'pyvelox':velox}
labels={'pyviper':['Viper (CarrySelect)','CarrySelect/viper'],'pyvelox':['Velox-Lang','SarperTheCreator/velox-lang']}
def register(reg):
 reg('pyviper','python',['-B','/tools/pymuz11/vp.py'],[('let x = 6; print x * 7;\n','42\n'),('print "a" ++ "b";\n','ab\n'),(viper('a\\b\n'),'a\\b\n')],'github.com/CarrySelect/viper')
 reg('pyvelox','python',['-B','/tools/pymuz11/ve.py'],[('deger x = 6\nyaz(x * 7)\n','42\n'),('yaz("a" + "b")\n','ab\n'),(velox('a\\b\n'),'a\\b\n')],'github.com/SarperTheCreator/velox-lang')
def senegal(s):
 import cmorg
 return cmorg.senegal(s).replace("'",r"\x27").replace(r'\"',r'\x22').replace('"',"'")

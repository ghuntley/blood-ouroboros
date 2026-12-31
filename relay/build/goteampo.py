from goteaml import line
def omaris(s):
 t=line(s)
 assert chr(92) not in t and '\n' not in t and ' #' not in t
 return 'out "'+t.replace('"',chr(92)+'"')+'"\n'
wrap={'omaris':omaris}
labels={'omaris':['Omaris','Mcalrifle789/Omaris']}
def register(reg):
 reg('omaris','python',['-B','/tools/goteampo/orun.py'],[('let n = 6\nout n * 7','42\n'),('out "abc"','abc\n'),('repeat 3 as i\n out i\nend', '1\n2\n3\n')],'github.com/Mcalrifle789/Omaris')

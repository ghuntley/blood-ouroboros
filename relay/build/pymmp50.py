def ne0gi(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'");\n'
wrap={'ne0gi':ne0gi}
labels={'ne0gi':['Ne0giLang','J16N/ne0giLang']}
def register(reg):
 reg('ne0gi','python',['-B','/tools/pymmp50/run.py'],[('let x = 6; print(x * 7);\n','42\n'),('fn mask(x) { return x ^ 3; } print(mask(7));\n','4\n'),(ne0gi("a'b\\n\n"),"a'b\\n\n")],'github.com/J16N/ne0giLang')
def urmom(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"',r'\x22').replace("'",r'\x27').replace('$',r'\x24').replace(' ',r'\x20').replace('\n',r'\n')
 return "println('"+t+"')\n"

def orange(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
wrap={'orange':orange}
labels={'orange':['Orange','Div072/Orange']}
def register(reg):
 reg('orange','python',['-B','/tools/pymmp29/run.py'],[('var a = 6; print(a * 7)\n','42\n'),('if 8 > 3 { print(4) }\n','4\n'),(orange("a'b\\n\n"),"a'b\\n\n")],'github.com/Div072/Orange')
def nexthon(s):
 assert s.endswith('\n')
 esc=s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')
 return "print('"+esc.replace('"',"'+json_encode('')[0]+'")+"')\n"

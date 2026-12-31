import re
def lx(s):
 return "print('"+s.replace('\\','\\\\').replace("'","\\'")+"');\n"
def mintpl(s):
 assert s and not s[0].isspace()
 return '[:>'+re.sub(r'[\\\[\]{}]',lambda m:'\\'+m[0],s)+']'
wrap={'lx':lx,'mintpl':mintpl}
labels={'lx':['Lx','ppyne/lx'],'mintpl':['MinTPL','radiant64/mintpl']}
def register(reg):
 reg('lx','cmoraclx',[],[('print(6*7);\n','42'),('$a=5;print($a+3);\n','8'),(lx("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/ppyne/lx')
 reg('mintpl','cmoracmintpl',[],[('[#>6 * 7]\n','42\n'),('[#>5 + 3]\n','8\n'),(mintpl('a>[b]{c}\n\\d\n'),'a>[b]{c}\n\\d\n')],'github.com/radiant64/mintpl')

import re
def qs21(s):
 assert '\0' not in s
 t=re.sub(r'["{}:>\r\n\t ]',lambda m:'{chr>'+str(ord(m[0]))+'}',s)
 return '{io>p:'+t+'}\n'
def seacucumber(s):
 assert s.endswith('\n') and '"' not in s
 return 'puts("'+s[:-1]+'")\n'
wrap={'qs21':qs21,'seacucumber':seacucumber}
labels={'qs21':['Quacking Script','qs-lang/qs21'],'seacucumber':['Seacucumber','rmrt1n/seacucumber']}
def register(reg):
 reg('qs21','cmorabqs21',[],[('{io>p:{clc>6>*>7}}\n','42'),('{io>p:{strlen>abcde}}\n','5'),(qs21(' a>:{b}"\nc\\d\n'),' a>:{b}"\nc\\d\n')],'github.com/qs-lang/qs21')
 reg('seacucumber','cmorabseacucumber',[],[('puts(6 * 7)\n','42\n'),('let a = 5 puts(a + 3)\n','8\n'),(seacucumber("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/rmrt1n/seacucumber')

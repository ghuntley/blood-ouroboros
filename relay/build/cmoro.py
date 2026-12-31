def beryl(s):
 return 'print-exactly "'+s.replace('"','" quote "')+'"\n'
wrap={'beryl':beryl}
labels={'beryl':['Beryl','KarlAndr1/beryl']}
def register(reg):
 reg('beryl','cmoroberyl',[],[('let x = 5\nprint (x + 3)\n','8\n'),('print (6 * 7)\n','42\n'),(beryl('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/KarlAndr1/beryl')

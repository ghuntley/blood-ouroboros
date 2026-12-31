def simplex(s):
 assert s.endswith('\n') and '\0' not in s
 return '0>"""'+s[:-1]+'"<H\n'
wrap={'simplex':simplex}
labels={'simplex':['Simplex','Original Rust implementation of Simplex integer subset']}
def register(reg):
 reg('simplex','worldmpsx',[],[('6>7*o','42'),('3[oq]','321'),('65v66h^h','BA'),(simplex('a""b\\c\nd\n'),'a""b\\c\nd\n')],'github.com/ConorOBrien-Foxx/Simplex')

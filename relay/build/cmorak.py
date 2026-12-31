def bread(s):
 t=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return '@write("'+t+'")\n'
wrap={'bread':bread}
labels={'bread':['Bread (ss7m)','ss7m/bread']}
def register(reg):
 reg('bread','cmorakbread',[],[('@write(6*7)\n','42'),('@write(3+8)\n','11'),(bread('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/ss7m/bread')

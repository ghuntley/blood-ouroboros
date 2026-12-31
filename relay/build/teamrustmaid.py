def maid(s):
 assert s.endswith('\n')
 return 'serve("' + s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')+'");\n'
wrap={'maidcode':maid}
labels={'maidcode':['Maid','xqyet/MaidCode 1.1.0']}
def register(reg):
 reg('maidcode','teamrustmaid',[],[('serve(6 * 7);','42\n'),('obj gain = 4; serve(gain + 9);','13\n'),(maid('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/xqyet/MaidCode')

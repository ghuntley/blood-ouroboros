def xnxl(s):
 assert s.endswith('\n')
 raw=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')
 return 'let relay = "'+raw+'"\nprint(relay)\n'
wrap={'xnxl':xnxl}
labels={'xnxl':['NXL (xanmoy)','xanmoy/nxl']}
def register(reg):
 reg('xnxl','teamrustxnxl',[],[('let z = true\nlet a = z\nprint(a)','true\n'),('let x = 42\nprint(x)','42\n'),(xnxl('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/xanmoy/nxl')

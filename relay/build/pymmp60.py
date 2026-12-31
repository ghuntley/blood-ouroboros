def pystacky(s):
 assert s.endswith('\n') and '"' not in s
 return 'push "' + s[:-1] + '"\ncallnative print\n'
wrap={'pystacky':pystacky}
labels={'pystacky':['PyStacky','NTMDev-2/Stacky']}
def register(reg):
 reg('pystacky','python',['-B','/tools/pymmp60/run.py'],[('push 7\npush 2\ncallnative add\ncallnative print\n','9\n'),('push 7\npush 2\ncallnative sub\ncallnative print\n','5\n'),(pystacky("Print['hey']\n"),"Print['hey']\n")],'github.com/NTMDev-2/Stacky')
# PyStacky treats semicolons after inner apostrophes as comment starts.
def nyasafe(s):
 from pymmp59 import nyascript
 return nyascript(s).replace(';',r'\x3b')

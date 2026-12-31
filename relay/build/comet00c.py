def emit(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
 return '{ y2milestone("%1", "'+t+'"); }\n'
wrap={'ycp':emit}
labels={'ycp':['ycp','YaST YCP blocks and milestone logging / CPython WASI']}
def register(reg):
 reg('ycp','python',['-B','/tools/comet00c/ycp.py'],[
 ('{ integer i = 0; while(i<3) { i=i+1; y2milestone("n=%1",i); }}','n=1\nn=2\nn=3\n'),
 ('{ integer n = 2+3*4; if(n==14) y2milestone("ok"); else y2milestone("bad"); }','ok\n'),
 ('{ string s = "\\101"; y2milestone("%1!",s); return 0; y2milestone("never"); }','A!\n'),
 ('{ boolean b=true; if(b) { integer i=8; y2milestone("%1 %2",i,b); }}','8 true\n'),
 (emit('x%1"\\\ny\n'),'x%1"\\\ny\n')],'doc.opensuse.org/projects/YaST/SLES11/tdg/Book-YCPLanguage.html')

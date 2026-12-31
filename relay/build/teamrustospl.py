def ospl(s):
 return 'print "' + s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')+'";\n'
wrap={'ospl':ospl}
labels={'ospl':['OSPL','ospl 0.2.0']}
def register(reg):
 reg('ospl','teamrustospl',[],[('def x = 6; print x * 7;','42'),('if 1 < 3 { print "ok"; };','ok'),(ospl('a"b\\c\nd\n'),'a"b\\c\nd\n')],'crates.io/crates/ospl/0.2.0')

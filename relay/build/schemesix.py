def regrep(s):
 assert not s.startswith('~')
 return '^~(.)/$1\n//\n~'+s
def regxy(s):
 text=s.replace(chr(92),chr(92)*2).replace('/',chr(92)+'/').replace('$',chr(92)+'$').replace('\n',chr(92)+'n').replace('\r',chr(92)+'r')
 return 'a/^/'+text+'/\n'
wrap={'regrep':regrep,'regxy':regxy}
labels={'regrep':['RegRep','Local Scheme / QuickJS regex'],'regxy':['REGXY','Local Scheme / QuickJS regex']}
def register(reg):
 for k,ts in [
 ('regrep',[('aa/b\nb/c\n//\naaaa','cc'),('ab/b\n//\naaaab','b'),('(.)(.)x/$2$1\n//\nabxcdx','badc')]),
 ('regxy',[('a/^/aaa/\nb/a/b/\nc/a/b\n','bbb'),('a/^/abc123/\nb/([a-z]+)([0-9]+)/$2-$1/\n','123-abc'),('a/^/abc/\nb/x/d\nc/c/z/\nd/$/!/', 'abz!')])]:
  reg(k,'qjs',['--std','--script','/tools/schemesix/driver.js',k],ts,'esolangs.org/wiki/'+labels[k][0])

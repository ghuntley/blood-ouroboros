import json,re
def condit(s):
 assert '\r' not in s
 return 'when a=0 then set a=1 put '+json.dumps(s,ensure_ascii=False)+'\n'
def thutu(s):
 assert s.isascii() and s.isprintable() or all(32<=ord(c) or c=='\n' for c in s)
 body=re.sub(r'([^\w ])',lambda m:'=n' if m[1]=='\n' else '=q' if m[1]=='=' else '='+m[1],s)
 return '/^=1$/'+re.sub(r'([\\/$])',r'\\\1',body)+'=x=9/\n'
wrap={'condit':condit,'thutu':thutu}
rows=[
 ('condit','Condit','Talk:Condit',('when a<3 then set a=a+1 put a\n','123'),('when a=0 then set A="cat" set a=1\nwhen A="cat" then put A+"s" set A=""\n','cats'),'when 1 then put (\n'),
 ('thutu','Thutu','Thutu',('/^=1$/ab/\n/^(a)(b)$/$2$1=x=9/\n','ba'),('/=1/@\n /=1/aaa/\n /aa/a/\n.\n/^a$/ok=x=9/\n','ok'),'/foo/\n')]
labels={n:[label,'Original interpreter / QuickJS'] for n,label,*_ in rows}
def register(reg):
 for n,_,spec,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineads-'+n+'.js'],[a,b],'esolangs.org/wiki/'+spec)

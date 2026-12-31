from json import dumps as q
from goteamd import raw,clean
from next import xml
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def nut(s):
 assert all(not x.lstrip().startswith('"""') for x in s.splitlines())
 return 'pkg main\nfun Main(){ Print("""\n'+s+'\n""") }\n'
def xslt(s):
 return xml('<xsl:text>'+s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')+'</xsl:text>').replace('"',"'")+'\n'
wrap={
 'nutria':nut,
 'gicel':lambda s:'main := '+q(s,ensure_ascii=False),
 'engo':lambda s:'show '+q(lf(s))+'.\n',
 'gomix':lambda s:'print('+q(s)+');',
 'yum':lambda s:'say('+q(s).replace('$','\\$')+').',
 'prose':lambda s:'say '+raw(lf(s))+'\n',
 'thingscript':lambda s:'out := import("fmt"); out.println('+raw(lf(s))+')\n',
 'jisp':lambda s:'(std.out.puts '+clean(s)+')\n',
 'movejs':lambda s:'std.out.puts '+q(s).replace("'",'\\u0027')+'\n',
 'xslt':xslt,
}
rows=[
 ('nutria','Nutria','nutria-lang/nutriac',('pkg main\nfun Main(){ Print(6*7) }','42'),(nut('Hi'),'Hi')),
 ('gicel','GICEL','cwd-k2/gicel',('import Prelude; main := 6 * 7','42'),('main := "hello"','hello')),
 ('engo','Engo','sabtain05/engo',('show 6 times 7.','42\n'),('show "hello".','hello\n')),
 ('gomix','Go-Mix','akashmaji946/go-mix',('print(6*7);','42'),('print("hi");','hi')),
 ('yum','Yum','Proxima101n/yum',('say(6*7).','42'),('say("Hi").','Hi')),
 ('prose','Prose','PaoloBozzini/prose',('say 6 times 7','42\n'),('say "hello"','hello\n')),
 ('thingscript','ThingScript','thingsme/thingscript',('out := import("fmt"); out.println(6*7)','42\n'),('out := import("fmt"); out.println("Hi")','Hi\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteamj'+n,[],[a,b],'github.com/'+url)

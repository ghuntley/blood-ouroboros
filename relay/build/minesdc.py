def denstack(s):
 assert s.endswith('\n') and '"' not in s and len(s)>2
 return '"'+s[:-1]+'" .\n'
def carlo(s):
 assert s.endswith('\n')
 val=s[:-1].encode('unicode_escape').decode('ascii').replace("'",r'\x27').replace('"',r'\x22')
 return "create text msg = '"+val+"'\ndisplay msg\n"
def soplang(s):
 assert s.endswith('\n')
 x=s[:-1]
 q,r=sorted(['"',"'"],key=x.count)
 return 'qor('+q+x.replace(q,q+'+'+r+q+r+'+'+q)+q+')\n'
wrap={'denstack':denstack,'carlo':carlo,'soplang':soplang}
labels={'denstack':['Den','aegontargaryen120/den-lang'],'carlo':['Carlo','Githubuser832732/carlo'],'soplang':['Soplang','soplang/soplang-interpreter']}
def register(reg):
 for n,samples in [('denstack',[('6 7 * .\n','42\n'),('"foo" "bar" + .\n','foobar\n')]),('carlo',[('create int n = 6\nn = n * 7\ndisplay n\n','42\n'),('create text s = "Hi"\ndisplay s + "!"\n','Hi!\n')]),('soplang',[('door n = 6\nqor(n * 7)\n','42\n'),('qor("Salaan!")\n','Salaan!\n')])]:
  t="Hi'π\\\nthere\n"
  reg(n,'python',['-B','/tools/minesdc/'+n[0]+'run.py'],samples+[(wrap[n](t),t)],'github.com/'+labels[n][1])

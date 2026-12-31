def guppty(s):
 assert s.endswith('\n')
 def line(t):
  return 'out('+" + '\"' + ".join('"'+part+'"' for part in t.split('"'))+')\n'
 return ''.join(line(t) for t in s[:-1].split('\n'))
wrap={'guppty':guppty}
labels={'guppty':['Guppty','adrian-1-cardona/guppty']}
def register(reg):
 reg('guppty','teamrustgc',[],[('out(6*7)','42\n'),('out("Hi")','Hi\n'),('out("a" + \'"\' + "b")','a"b\n')],'github.com/adrian-1-cardona/guppty')

import json
def pinecone(s):
 assert s.endswith('\n') and s.isascii()
 return 'print: '+json.dumps(s[:-1]).replace('{{','{"+"{')+'\n'
def wikitext(s):
 assert ']]' not in s and not s.startswith('User:')
 return '[['+s+']]{{WIP}}\n'
def simplemd(s):
 assert s.endswith('\n')
 return '<def|emit|@1@><emit|'+s[:-1].translate({ord(c):chr(96)+c for c in chr(96)+'"%<|>#[]@'})+'>\n'
wrap={'pinecone':pinecone,'wikitext':wikitext,'simplemd':simplemd}
labels={'pinecone':['Pinecone','Scalar expressions and string methods / QuickJS'],'wikitext':['Wikitext','Stack templates and loops / QuickJS'],'simplemd':['SIMPLE (preprocessor)','David Madore macro subset / QuickJS']}
tests={
'pinecone':[('n: 7\nprint: n * 6','42\n'),('s: "ab"+"cd"\nprint: s.len\nprint: s.sub: 1, 3','4\nbc\n')],
'wikitext':[('[[a]][[b]]{{WIP}}{{WIP}}','ba'),('[[left]][[right]]{{Stub}}{{WIP}}','left')],
'simplemd':[('<def|pair|@2@:@1@><pair|red|blue>','blue:red'),('<def|twice|@1@@1@><twice|<head|foo>>','ff')]}
bad={'pinecone':'print: neverBound','wikitext':'{{WIP}}','simplemd':'<missing>'}
def register(reg):
 for n,(name,_) in labels.items():
  ref={'pinecone':'github.com/wmww/Pinecone','simplemd':'www.madore.org/~david/programs/simple/simple.html'}.get(n,'esolangs.org/wiki/'+name)
  reg(n,'qjs',['--std','--script','/tools/pulse22a-'+n+'.js'],tests[n],ref)

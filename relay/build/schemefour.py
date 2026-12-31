def rebel(s):
 return 'x/x/$>'+s.replace(chr(92),chr(92)*2).replace('/','\\/').replace('$','$$')
wrap={'rebel':rebel}
labels={'rebel':['REBEL','Local Scheme / QuickJS regex']}
def register(reg):
 reg('rebel','qjs',['--std','--script','/tools/schemefour/rebel.js'],[
  ('aaa/a/b/b/$>1','111'),
  ('cat42/([a-z]+)([0-9]+)/$>$2:$1','42:cat'),
  ('ba/a/$>A/b/a','AA'),
  ('Hello, World!/.+/$>$0','Hello, World!')],
  'github.com/kendfrey/Rebel/tree/4a954e45d6b3fade4f8b6cba50460804878a0ad9')

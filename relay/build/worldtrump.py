def trumpscript(s):
 assert s.endswith('\n') and '"' not in s
 assert s.replace('__INSERT_TABLE__','').islower() and s.replace('__INSERT_TABLE__','').lower()==s.replace('__INSERT_TABLE__','')
 return 'say "'+s[:-1]+'" America is great.\n'
wrap={'trumpscript':trumpscript}
labels={'trumpscript':['TrumpScript','samshadwell/TrumpScript compiler on WASI Python']}
def register(reg):
 reg('trumpscript','python',['-B','/tools/worldtrump/run.py'],[
 ('say "Hello World" America is great.\n','hello world\n'),
 ('tell 1000006 times 1000007 America is great.\n','1000013000042\n'),
 ('say 1000042 plus 1000012 America is great.\n','2000054\n'),
 ('say "xyz" tell "OK" America is great.\n','xyz\nok\n')],'github.com/samshadwell/TrumpScript/tree/3793b905925b55c0296b066586c7d612c7220ca0')

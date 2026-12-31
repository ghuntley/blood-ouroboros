def reregex(s):
 assert s.endswith('\n') and not s.startswith('!') and '\\' not in s and '__RRHASH__' not in s
 return r'^!//__RRHASH__/\#/!!!'+s[:-1].replace('#','__RRHASH__').replace('/','\\/').replace('\n','\\n')+'\n'
wrap={'reregex':reregex}
labels={'reregex':['ReRegex','Independent QuickJS interpreter']}
examples=[('a/b/some probably really long string','some probbbly reblly long string\n'),('aa/a/aaaaaaaa','a\n'),('([a-z])([0-9])/$2$1/a1b2','12ab\n'),('a/b/b/c/aaab','cccc\n')]
def register(reg):
 reg('reregex','qjs',['--std','--script','/tools/teamjsmineuzr-reregex.js'],examples,'github.com/TehFlaminTaco/ReRegex/tree/949ea9f924601db0a97b8f9168afc6fb992fbf15')

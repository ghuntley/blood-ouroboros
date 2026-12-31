def help_pp(s):
 assert s.strip()==s and not s.startswith('#') and '\n#' not in s
 return '# ^!(.) := \\1\n!'+s
wrap={'help_pp':help_pp}
labels={'help_pp':['HELP','Local Scheme / QuickJS regex']}
def register(reg):
 reg('help_pp','qjs',['--std','--script','/tools/schemeseventeen/help.js'],[
 ('# (\\w+):(\\w+) := \\2/\\1\nred:fox hot:dog','fox/red dog/hot'),
 ('# skip whitespace\n# a := z\n# z := b\na a\n a','bbb'),
 ('# start := # abc := xyz\nstart\nabc','xyz'),
 ('# reduce whitespace\nhow    many\nlines','how many lines')],
 'github.com/AnotherTest/HELP')

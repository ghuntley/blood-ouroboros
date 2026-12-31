def say(s):
 assert s.endswith('\n') and '<' not in s and s.strip()==s[:-1] and s[0] not in '/>='
 return '<span>'+s[:-1]+'</span>\n'
wrap={'equal':say}
labels={'equal':['Equal','equal-lang/equal / QuickJS']}
tests=[('<span><form title="*"><label>6</label><label>7</label></form></span>','42\n'),('<a id="word">Hello</a><span><a href="word"></a></span>','Hello\n')]
def register(reg):
 reg('equal','qjs',['--std','--script','/tools/teamjsmineehi-equal.js'],tests,'github.com/equal-lang/equal/tree/1d429a25eec27e0bd1994e17eac9acbb3876d0f8')

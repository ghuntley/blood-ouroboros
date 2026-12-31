from urllib.parse import quote
def toyscript(s):
 assert s.endswith('\n')
 return "def emit(x):\n console.log(decodeURIComponent(x))\nemit('"+quote(s[:-1],safe='')+"')\n"
wrap={'toyscript':toyscript}
labels={'toyscript':['ToyScript','after12am/toyscript / QuickJS']}
tests=[('if 2 is 2:\n console.log(6 * 7)\n','42\n'),('def repeat(s):\n    return s+s\nconsole.log(repeat("hi"))\n','hihi\n')]
def register(reg):
 reg('toyscript','qjs',['--std','--script','/tools/teamjsmineqti-toyscript.js'],tests,'github.com/after12am/toyscript/tree/8e8b8016db6b193b42a810040260ebe3dce434fd')

import json
def emit(s):
 assert s.endswith('\n')
 return 'log('+json.dumps(s[:-1])+')\n'
wrap={'epoxy48':emit}
labels={'epoxy48':['Epoxy','Local variables, sequence literals and iteration subset / QuickJS']}
def register(reg):
 reg('epoxy48','qjs',['--std','--script','/tools/arc49748d.js'],controls,'rosettacode.org/wiki/Category:Epoxy')
controls=[('var n: 0 iter v of [4,5,6] do n+: v cls log(n)', '15\n'), ('iter x of [2,3] do log(x*x) cls', '4\n9\n'), ('var s: "red" s+: " fox" log(s)', 'red fox\n')]
negative='log(missing)'

def swym(s):
 assert '"""' not in s and not s.endswith('"')
 return 'output("""'+s+'""")\n'
wrap={'swym':swym}
labels={'swym':['Swym','LaurieCheers/Swym / QuickJS']}
tests=[('(6*7).println','42\n'),('"red".print','red')]
def register(reg):
 reg('swym','qjs',['--std','--script','/tools/teamjsmineqtp-swym.js'],tests,'github.com/LaurieCheers/Swym/tree/7b56a25d488b09c618def2d57e4a3d3566e0db80')

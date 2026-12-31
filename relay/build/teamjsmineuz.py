import json
def wibuscript(s):
 assert s.endswith('\n')
 return 'mite('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'wibuscript':wibuscript}
labels={'wibuscript':['WibuScript','wibuscript / QuickJS']}
def register(reg):
 reg('wibuscript','qjs',['--std','--script','/tools/teamjsmineuz-wibuscript.js'],[('kore n = 6\nmite(n*7)','42\n'),('kore daftar = [1,3,5]\nmite(daftar[1])','3\n')],'github.com/Rafli161102/wibuscript/tree/bccb80f58759ce964d8745645844bc7af0f5c686')

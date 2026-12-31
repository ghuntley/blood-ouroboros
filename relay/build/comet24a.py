def scopes(s):
 assert s.endswith('\n') and '\r' not in s
 return ''.join('print """"'+line+'\n' for line in s[:-1].split('\n'))
wrap={'scopes':scopes}
labels={'scopes':['scopes','Scopes bracket and nude expression subset / CPython WASI']}
def register(reg):
 reg('scopes','python',['-B','/tools/comet24a.py'],[('(print (+ 1 2 (3 * 4)))','15\n'),('print (.. "Red" "wood")','Redwood\n'),('(print (* (+ 2 4) 7))','42\n')],'scopes.readthedocs.io/en/latest/dataformat/')

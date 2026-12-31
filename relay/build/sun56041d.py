import json
def stripes(s):
 assert s.endswith('\n')
 text=json.dumps(s[:-1]).replace('\\(','\\\\u0028')
 return 'let message is '+text+';\nconsole.log(message);\n'
wrap={'stripe56041':stripes}
def install(w):pass
labels={'stripe56041':['Stripes','Lekovic 0.0.82 declarations, percentages and console / CPython WASI']}
controls={'stripe56041':[('let x is 50%; console.log(x * 84);','42\n'),('let m; m is "OK"; console.log(m);','OK\n'),('final x = 1_024; console.log((x - 24) / 5);','200\n')]}
bad={'stripe56041':'final x = 1; x is 2;'}
def register(reg):reg('stripe56041','python',['-B','/tools/sun56041d/stripes.py','stripe56041'],controls['stripe56041'],'registry.npmjs.org/stripes/-/stripes-0.0.82.tgz')

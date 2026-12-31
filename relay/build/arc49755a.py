def emit(s):
 assert ':' not in s and '\\' not in s
 return "v'"+s+":!\n"
wrap={'qualm':emit}
labels={'qualm':['Qualm','Working cell, integer conversion, addition and numbered storage / CPython WASI']}
negative='<1!'
def register(reg):
 reg('qualm','python',['-B','/tools/arc49755a/main.py'],[
 ('v6>0v7+<0!','13'),("v'004:iv5>2v8+<2!",'13'),("v'07:i!",'7'),("v2>1v3>0<1+<0s0!<0!",'35'),(emit('hello'),'hello')],'esolangs.org/wiki/Qualm')

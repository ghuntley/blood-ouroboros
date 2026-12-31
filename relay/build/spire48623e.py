import json
def encode(s):
 return 'add_var({str},s)_value();\nwith_var(s)_calc([s]&='+json.dumps(s)+');\nme_msg([s]);\n'
wrap={'diego':encode}
labels={'diego':['Diego','Diego variable posits, arithmetic and message actions / CPython WASI']}
controls=[('add_var({integer},a)_value(4);[a]_calc([a]^2-3);me_msg([a]);','13'),('dim(x)_dt(string)_v(Hi);with_var(x)_calc([x]&="!");me_msg([x]);','Hi!'),('add_var({str},x)_value(Hello); add_var(y)_value([x] World!);me_msg([y]);','Hello World!'),(encode('a"d\n'),'a"d\n')]
def register(reg):reg('diego','python',['-B','/tools/spire48623e.py'],controls,'rosettacode.org/wiki/Category:Diego')

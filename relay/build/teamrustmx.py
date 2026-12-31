from json import dumps
def frut(s):
 return 'native_write_stdout('+dumps(s,ensure_ascii=False)+');\n'
wrap={'frut':frut}
labels={'frut':['Frut','BenimFurka/frut_interp']}
def register(reg):
 reg('frut',"teamrustmx",[],[('native_write_stdout(6*7);', '42'), ('native_write_stdout("Hi");', 'Hi'), ('native_write_stdout("a\\nb");', 'a\nb')],'github.com/BenimFurka/frut_interp')

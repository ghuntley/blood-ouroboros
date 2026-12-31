import json
def main(body):
 return 'access(all) fun main(): String {\n'+body+'\n}\n'
def encode(s):
 return main('return '+json.dumps(s,ensure_ascii=False))
wrap={'cadenceflow':encode}
labels={'cadenceflow':['Cadence','Flow Cadence script entry points and typed expressions / CPython WASI']}
controls=[(main('let x: Int = 3 * 4\nreturn x.toString()'),'12'),(main('var s: String = "a"\ns = s.concat("bc")\nreturn s'),'abc'),(main('let x = "hello"\nreturn x.length.toString()'),'5'),(encode('X"\\\n\t'),'X"\\\n\t')]
def register(reg):reg('cadenceflow','python',['-B','/tools/spire48623b.py'],controls,'cadence-lang.org/docs/language/values-and-types/strings-and-characters')

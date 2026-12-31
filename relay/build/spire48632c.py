import json
def encode(s):
 assert s.endswith('\n')
 return 'El saludo es '+json.dumps(s[:-1],ensure_ascii=False)+'.\nDecilo.\n'
wrap={'inflexion32':encode}
labels={'inflexion32':['Inflexión','Masculine scalar indicative, imperative, clitic and loop subset / CPython WASI']}
controls=[('El contador está en 3.\nMientras el contador no esté en 0, hacé que el contador esté en el contador menos 1.\nDecí el contador.','0\n'),('El monto es 6 por 7.\nDecilo.','42\n'),('El total está en 1.\nHacé que el total esté en 5.\nDecí el total.','5\n'),(encode('Hola, mundo\n'),'Hola, mundo\n')]
bad=['El total es 1.\nHacé que el total esté en 9.','Decilo.']
def register(reg):reg('inflexion32','python',['-B','/tools/spire48632c/main.py'],controls,'github.com/Roderick-Consulting-Inc/inflexion')

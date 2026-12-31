
def encode(s):
 return ('+'*34 if '"' in s else '')+'"'+s.replace('"','"ò."')+'"ò;\n'
controls=[('"abc""def"ïòò','abcdef'),('23/+++++++*o','42'),('++<++++>O','2'),('"hot""dog"úò','hotdog'),(encode('x"y'),'x"y')]
bad=['ò','"open']

wrap={'veryminimal32':encode}
labels={'veryminimal32':['A very minimal esolang with a very few amount of instructions','String stacks, register, integers and tape subset / CPython WASI']}
def register(reg):
 reg('veryminimal32','python',['-B','/tools/arc49732d/main.py'],controls,'esolangs.org/w/index.php?title=A_very_minimal_esolang_with_a_very_few_amount_of_instructions&oldid=202432')

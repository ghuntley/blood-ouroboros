def mnlang(s):
 assert '"' not in s and s.endswith('\n')
 body=''.join('print("'+line+'");' for line in s[:-1].split('\n'))
 return 'function main() { '+body+' }\n'
def lun_quote(s):
 assert s.endswith('\n')
 a,b=[c for c in '@~|%^' if c not in s][:2]
 text=s[:-1].replace('\\',a).replace('"',b).replace("'","\\'").replace('\n','\\n')
 return f"use json; print('{text}'.replace('{a}','\\\\').replace('{b}',json.stringify('')[0]))\n"
wrap={'mnlang':mnlang}
labels={'mnlang':['language-interpreter (Maksym Nedashkivskyi)','MNedashkivskyi/language-interpreter']}
def register(reg):
 reg('mnlang','python',['-B','/tools/pyilal/run.py'],[('function main() { let a = 4; a = b(14); print(a); } function b(let c) {return c * 3;}','42\n'),(mnlang('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/MNedashkivskyi/language-interpreter')

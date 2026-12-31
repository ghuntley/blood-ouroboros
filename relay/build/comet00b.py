def lz(s):
 return 'main(input) := "'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')+'"\n'
wrap={'lambdazero':lz}
labels={'lambdazero':['lambda-zero','Call-by-need finite byte lists and functions / CPython WASI']}
controls=[
 ('main(input) ≔ reverse(take(4, "abcde"))\n','dcba'),
 ('inc(x) ≔ x + 1\nmain(input) ≔ map(inc, "ABC")\n','BCD'),
 ('fac(n) ≔ if n = 0 then 1 else n ⋅ fac(n ∸ 1)\nmain(input) ≔ showNatural(fac(5))\n','120'),
 ('firstArg(x, y) ≔ x\nforever(x) ≔ forever(x)\nmain(input) ≔ firstArg("ok", forever(0))\n','ok'),
 ('main(input) ≔ map(x ↦ x + 1, [64, 65]) ⧺ "!"\n','AB!'),
 (lz('x"\\y\n!'),'x"\\y\n!')]
def register(reg):
 reg('lambdazero','python',['-B','/tools/comet00b/lambda_zero.py'],controls,'github.com/clark800/lambda-zero')

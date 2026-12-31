def tpu(s):
 assert s.endswith('\n') and '\r' not in s
 return 'q := ASCII(34);\n'+''.join('MESSAGE("'+line.replace('"','"+q+"')+'");\n' for line in s[:-1].split('\n'))
wrap={'tpu43':tpu}
labels={'tpu43':['TPU','Local DEC TPU expressions and message buffer subset / CPython WASI']}
controls=[('a := "hello"; MESSAGE(SUBSTR(a,2,3));','ell\n'),('x := LENGTH("hello"); MESSAGE(STR(x*3+2));','17\n'),('MESSAGE(ASCII(65)+ASCII(66));','AB\n'),(tpu('a"b\n'),'a"b\n')]
def register(reg):reg('tpu43','python',['-B','/tools/pulse43c/tpu.py'],controls,'www.digiater.nl/openvms/doc/alpha-v8.3/83final/6020/6020pro_018.html')

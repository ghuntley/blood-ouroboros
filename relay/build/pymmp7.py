import json
def mazhalai(s):
 assert s.endswith('\n')
 return 'ezhuthu('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'mazhalai':mazhalai}
labels={'mazhalai':['Mazhalai','gokulsridhar/mazhalai']}
def register(reg):
 reg('mazhalai','python',['-B','/tools/pymmp7/run.py'],[('niral double(n):\n    n * 2\nezhuthu(double(21))\n','42\n'),('ezhuthu(6 * 7)\n','42\n'),(mazhalai('a"b\n'),'a"b\n')],'github.com/gokulsridhar/mazhalai')

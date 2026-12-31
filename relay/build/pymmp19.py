def nepalilang(s):
 assert s.endswith('\n')
 return 'पाठ q = JSONबनाऊ("")[0]\n'+''.join('देखाऊ("'+line.replace('"','" + q + "')+'")\n' for line in s[:-1].split('\n'))
wrap={'nepalilang':nepalilang}
labels={'nepalilang':['Nepali Language','amritchy286-pixel/Nepali-Language']}
def register(reg):
 reg('nepalilang','python',['-B','/tools/pymmp19/run.py'],[('पूर्णाङ्क n = 6\nदेखाऊ(n * 7)\n','42\n'),('देखाऊ("a" + "b")\n','ab\n'),(nepalilang('a"b\n'),'a"b\n')],'github.com/amritchy286-pixel/Nepali-Language')

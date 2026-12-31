from json import dumps
def lupus(s):
 assert s.endswith('\n')
 s=s[:-1]
 return '(print '+dumps(s,ensure_ascii=False)+')\n'
wrap={'lupus':lupus}
labels={'lupus':['Lupus','KyaruSan/Lupus']}
def register(reg):
 reg('lupus',"teamrustjc",[],[('(defstruct (Box a) (value a)) (print (Box-value (Box 42)))', '42\n'), ('(print "Hi")', 'Hi\n'), ('(print "a\\nb")', 'a\nb\n')],'github.com/KyaruSan/Lupus')

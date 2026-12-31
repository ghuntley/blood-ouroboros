from json import dumps
def dhad(s):
 assert s.endswith('\n') and not s.startswith('=')
 return 'التشغيل:\n  - اطبع: '+dumps(s[:-1].replace('{','{{').replace('}','}}'),ensure_ascii=False)+'\n'
wrap={'dhad':dhad}
labels={'dhad':['ضاد (Dhad)','maljefairi/dhad']}
def register(reg):
 reg('dhad','python',['-B','/tools/minedhad/run.py'],[('التشغيل:\n  - اطبع: "=٦ * ٧"\n','42\n'),('المتغيرات:\n  الاسم: مريم\nالتشغيل:\n  - اطبع: "مرحبا {الاسم}"\n','مرحبا مريم\n'),(dhad('a"b\\q{}\nπ\n'),'a"b\\q{}\nπ\n')],'github.com/maljefairi/dhad/tree/3a562abf61050688f8c8350f8993ebc0a6158788')
def compact(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '#' not in s and not s.startswith('=')
 k=next(c for c in '~^?@!$%' if c not in s)
 body=s[:-1].replace('{','{{').replace('}','}}').replace('"',k).replace("'","''")
 return "المتغيرات:\n  س: '"+body+"'\nالتشغيل:\n  - اطبع: =استبدل(س,'"+k+"',نص(['a'])[2])\n"

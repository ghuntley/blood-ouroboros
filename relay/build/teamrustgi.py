from json import dumps
def spaik(s):
 assert s.endswith('\n')
 s=s[:-1]
 return '(println "{}" '+dumps(s,ensure_ascii=False)+')\n'
wrap={'spaik':spaik}
labels={'spaik':['SPAIK','snyball/spaik']}
def register(reg):
 reg('spaik',"teamrustgi",[],[('(println (let ((x 7)) (* x 6)))', '42\n'), ('(println "{}" "Hi")', 'Hi\n'), ('(println "{}" "a\\nb")', 'a\nb\n')],'github.com/snyball/spaik')

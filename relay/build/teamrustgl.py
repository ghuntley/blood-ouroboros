from json import dumps
def vaca(s):
 assert s.endswith('\n')
 s=s[:-1]
 return '(println '+dumps(s,ensure_ascii=False)+')\n'
wrap={'vaca':vaca}
labels={'vaca':['Vaca','nahharris/vaca']}
def register(reg):
 reg('vaca',"teamrustgl",[],[('(println (let {x 6} (* x 7)))', '42\n'), ('(println "Hi")', 'Hi\n'), ('(println "a\\nb")', 'a\nb\n')],'github.com/nahharris/vaca')

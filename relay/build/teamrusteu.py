from json import dumps
def volo(s):
 return '1 ('+dumps(s,ensure_ascii=False)+')\n'
wrap={'volo':volo}
labels={'volo':['Volo','illanamonroe2-dev/volo']}
def register(reg):
 reg('volo',"teamrusteu",[],[('1 (6*7)', '42'), ('1 ("Hi")', 'Hi'), ('1 ("a\\nb")', 'a\nb')],'github.com/illanamonroe2-dev/volo')

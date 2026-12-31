from json import dumps
def yanxu(s):
 assert s.endswith('\n')
 s=s[:-1]
 return '言 '+dumps(s,ensure_ascii=False)+'；\n'
wrap={'yanxu':yanxu}
labels={'yanxu':['Yanxu','yanxulang/yanxu']}
def register(reg):
 reg('yanxu',"teamrustjk",[],[('定 数值 为 6；言 数值 * 7；', '42\n'), ('言 "Hi"；', 'Hi\n'), ('言 "a\\nb"；', 'a\nb\n')],'github.com/yanxulang/yanxu')

from json import dumps
def flare_fl(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'puts('+dumps(s,ensure_ascii=False)+')\n'
wrap={'flare_fl':flare_fl}
labels={'flare_fl':['Flare','hirokazumiyaji/flare']}
def register(reg):
 reg('flare_fl',"teamrustmm",[],[('puts(6*7)', '42\n'), ('puts("Hi")', 'Hi\n'), ('puts("a\\nb")', 'a\nb\n')],'github.com/hirokazumiyaji/flare')

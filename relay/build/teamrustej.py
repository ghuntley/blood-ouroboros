from json import dumps
def stapang(s):
 return 'push '+dumps(s,ensure_ascii=False)+'; print;\n'
wrap={'stapang':stapang}
labels={'stapang':['Stapang','robertosabau/Stapang']}
def register(reg):
 reg('stapang',"teamrustej",[],[('push 40; push 2; add; print;', '42'), ('push "Hi"; print;', 'Hi'), ('push "a\\nb"; print;', 'a\nb')],'github.com/robertosabau/Stapang')

import json
def xeg(text):
 return "'"+json.dumps(text,ensure_ascii=True)[1:-1].replace('\\"','\\u0022').replace("'","\\u0027")+"'\n"
wrap={'xeg':xeg}
labels={'xeg':['XEG','nekoyoubi/xript']}
def register(reg):
 reg('xeg','teamrustms',[],[('6*7','42'),('1 < 2 ? "yes" : "no"','yes'),("'hi'","hi")],'github.com/nekoyoubi/xript')

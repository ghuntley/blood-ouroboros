D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def cats(digits):
 return ''.join(chr(0x1f638+int(x)) for x in digits)
def num(n):
 return format(n,'o')+'88'
def expr(codes):
 return cats(''.join('31'+num(i)+num(c) for i,c in enumerate(codes))),{c:cats('54'+num(i)) for i,c in enumerate(codes)}
def dynamic(d):
 return d.translate(expr(list(map(ord,alpha)))[1])
class Program(str):pass
def unicat(s):
 codes=list(dict.fromkeys(map(ord,alpha+s.replace(D,''))))
 pre,ops=expr(codes)
 p=Program(pre+D.join(x.translate(ops) for x in s.split(D))+'\n')
 p.target=s
 return p
def uni_cats(s):
 if not hasattr(s,'target'):
  from pymuz44 import uni_single
  return uni_single(s)
 from pymuz44 import uni_single
 q=uni_single(s.target).split('let message = ',1)[1].split('\n',1)[0]
 return """func render():
    let message = """+q+"""+chr(10)
    let codes = list(dict.fromkeys(map(ord,'0123456789abcdefX'+message)))
    let cats = lambda digits: ''.join(chr(128568+int(x)) for x in digits)
    let num = lambda n: format(n,'o')+'88'
    let pre = cats(''.join('31'+num(i)+num(c) for i,c in enumerate(codes)))
    let ops = {c:cats('54'+num(i)) for i,c in enumerate(codes)}
    show pre+message.translate(ops)
render()
"""
wrap={'unicat':unicat}
labels={'unicat':['Unicat','Tekiter/unicat']}
def register(reg):
 reg('unicat','python',['-B','/tools/pymuz48/start.py'],[(cats('31088688'+'31188788'+'788088188'+'44088'+'88')+'\n','42'),(cats('31088101885408888')+'\n','A'),(unicat("hello!\n"),"hello!\n")],'github.com/Tekiter/unicat')

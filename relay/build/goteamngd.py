from goteaml import line
import html
def hypohtml(s):
 t=line(s)
 assert t[0]==t[-1]=='"' and '\r' not in t
 return '<s>'+html.escape(t[1:-1],quote=False)+'</s><output></output>\n'
def plz(s):
 t=line(s)
 assert '"' not in t
 return '"'+t+'"\n'
def lisgo(s):
 t=line(s)
 quote=min(['"',"'"],key=t.count)
 other="'" if quote=='"' else '"'
 alt=quote+' '+other+quote+other+' '+quote
 return '(print (+ '+quote+t.replace(quote,alt)+quote+' '+quote+quote+'))\n'
wrap={'hypohtml':hypohtml,'plz':plz,'lisgo':lisgo}
labels={'hypohtml':['HTML, the programming language','angelofallars/hypo'],'plz':['PLZ','MYKatz/PLZ'],'lisgo':['LisGo','eugenioenko/LisGo']}
def register(reg):
 for n,t,b,out in [('hypohtml','<data value="41"></data><data value="1"></data><dd></dd><output></output>','<s>a&amp;b</s><output></output>','"a&b"\n'),('plz','let x be 7 plz\nx*6 plz',plz('hi\n'),'hi\n'),('lisgo','(print (* 6 7))',lisgo('hi\n'),'hi\n')]:
  reg(n,'goteamngd'+n,[],[(t,'42\n'),(b,out)],'github.com/'+labels[n][1])

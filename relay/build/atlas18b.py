import re
def source(s):
    terms=[]
    for x in re.split(r'([(){}";,$\s])',s):
        if not x:continue
        atom='chr('+str(ord(x))+')' if x.isspace() or x in '(){}";,$' else x
        terms.append('output('+atom+');')
    return 'main{'+''.join(terms)+'}\n'
wrap={'voclex':source}
labels={'voclex':['Voclex','Voclex function interpreter / Python WASI']}
def register(reg):
    reg('voclex','python',['-B','/tools/atlas18b/main.py'],[
      ('main{set(x,6);output(*(get(x),7));}','42'),
      ('main{outputln(strcat(strrev(CBA),strtolow(XYZ)));}','ABCxyz\n'),
      ('yes{output(ok);}main{if(=(ord(chr(65)),65),{yes();},{output(no);});}','ok'),
      ('main{outputln(Hello$COM$ world!);}', 'Hello, world!\n'),
      (source('a";(){}\n'), 'a";(){}\n')
    ],'esolangs.org/w/index.php?title=Voclex&oldid=51986')

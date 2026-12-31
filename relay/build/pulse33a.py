"""Checked Spec# generates register operations, Informal and Uncomment."""
import json
D='__INSERT_TABLE__'
def code(c):return '%02x0001x'%ord(c)
codes={i:code(chr(i)) for i in range(128)}
class Layer(str):pass
def layer(text,src):
    z=Layer(text);z.source=getattr(src,'source',src)
    return z
def uncomment(s):
    assert s.isascii()
    return layer(D.join(p.translate(codes) for p in s.split(D)),s)
def informal(s):
    assert '"' not in s and '\n' not in s
    return layer('I\'m like, "'+s+'"!',s)
def regtypestr(s):
    assert '\n' not in s
    return layer('#+"' + '"o#+"#"[0]:-o#+"'.join(s.split('"'))+'"o',s)
def specsharp(s):
    if hasattr(s,'source'):
        a,z=regtypestr(informal(D)).split(D)
        assert s==a+uncomment(s.source)+z
        src=s.source
        code='System.Console.Write('+json.dumps(a)+');foreach(char c in t){System.Console.Write("{0:x2}0001x",(int)c);}System.Console.Write('+json.dumps(z)+');'
    else:src=s;code='System.Console.Write(t);'
    return 'class Relay{static void Main(){string! t='+json.dumps(src)+';assert t!=null;'+code+'}}\n'
wrap={'specsharp':specsharp,'regtypestr':regtypestr,'informal':informal,'uncomment':uncomment,}
labels={'specsharp':['Spec Sharp','Local Spec# non-null type, assertion and iteration subset / CPython WASI'],
'regtypestr':['REG.TYPE = STR TRUE','Local circular string and label interpreter / CPython WASI'],
'informal':['Informal','Local statement, comparison and variable subset / CPython WASI'],
'uncomment':['Uncomment','Local hexadecimal stack evaluator / CPython WASI'],
}
refs={'specsharp':'www.microsoft.com/en-us/research/project/spec/',
'regtypestr':'REG.TYPE_%3D_STR_TRUE&oldid=175951','informal':'Informal&oldid=120717',
'uncomment':'Uncomment&oldid=71019'}
tests={
'specsharp':[('class A{static void Main(){string! t="ab";assert t!=null;foreach(char c in t){System.Console.Write("{0:x2}",(int)c);}}}','6162'),
('class B{static void Main(){string! t="Hi";foreach(char c in t){System.Console.Write(c);System.Console.Write(c);}}}','HHii')],
'regtypestr':[('#+"bee""e"->"a"[0]:+o','caa'),('#+"ab"[1]:AA+=[A]o[3]o','ab'),('#+"xy"[1]+"z"<o','xzy')],
'informal':[('She feels like a happy little tree! She\'s bigger than before, mate! See her.','3'),
('If yes, then see a red flower otherwise see no.','1'),('It feels so "hi", see it!','hi')],
'uncomment':[('060704x0101x','42'),('034403x0001x','A'),('09020005x0101x','0'),('03070105x0101x','1')],
}
def register(reg):
    for k,url in refs.items():
        reg(k,'python',['-B','/tools/pulse33a/'+k+'.py'],tests[k],url if k=='specsharp' else 'esolangs.org/w/index.php?title='+url)

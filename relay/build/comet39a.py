import json,re

def dragon(s):
    return ''.join('eecho '+json.dumps(part)+'\n' for part in re.split(r'(?<=#)(?=\{)',s))

def oxy(body):
    return 'class method Main(args: array of String): Int32;\nbegin\n'+body+'\nend;\n'

def oxygene(s):
    if not s.endswith('\n'):raise ValueError('requires final LF')
    return oxy('\n'.join("RemObjects.Elements.RTL.writeLn('"+line.replace("'","''")+"');" for line in s[:-1].split('\n')))

def route(body):
    return 'loadmodule "pv.so"\nloadmodule "xlog.so"\nmodparam("xlog","buf_size",268435456)\nrequest_route {\n'+body+'\nexit;\n}\n'

def kamailio(s):
    return route('$var(text) = '+json.dumps(s)+';\nxlog("L_INFO", "$var(text)");')
wrap={'dragonstone':dragon,'oxygene':oxygene,'kamailio':kamailio}
labels={'dragonstone':['Dragonstone','Dragonstone expression and interpolation subset / CPython WASI'],
        'oxygene':['Oxygene','Oxygene console method subset / CPython WASI'],
        'kamailio':['Kamailio Script','Kamailio request_route and xlog subset / CPython WASI']}
controls={
'dragonstone':[('con first = 20\nvar mul = 2\necho first * mul','40\n'),
               ('name = "Jo"\neecho "Hi #{name}!"','Hi Jo!'),
               ('x = 3\nx = x + 4\necho x >= 5 ? "yes" : "no"','yes\n')],
'oxygene':[(oxy('var v := 7;\nwriteLn(v * 6);'),'42\n'),
           (oxy("var name := 'Jo';\nwriteLn('Hello ' + name);"),'Hello Jo\n'),
           (oxy("var i := 4;\ni := i + 1;\nwriteLn(i);\nexit;\nwriteLn(0);"),'5\n')],
'kamailio':[(route('$var(n) = 6 * 7;\nxlog("result=$var(n)");'),'result=42'),
            (route('$var(x) = "sip:" + "example";\nxlog("L_INFO", "<$var(x)>");'),'<sip:example>'),
            (route('$var(a) = 4;\n$var(b) = $var(a) + 1;\nxlog("$var(a)-$var(b)");'),'4-5')]}
bad={'dragonstone':'echo missing','oxygene':oxy('writeLn(missing);'),'kamailio':route('xlog("bad";')}
refs={'dragonstone':'github.com/Vallereya/dragonstone','oxygene':'elements.docs.remobjects.com/Oxygene/Statements/Case/','kamailio':'www.kamailio.org/docs/modules/stable/modules/xlog.html'}
def register(reg):
    for n in wrap:
        reg(n,'python',['-B','/tools/comet39a/'+n+'.py'],controls[n],refs[n])

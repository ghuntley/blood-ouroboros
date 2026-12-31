def allchar(s):
    return "'"+s.replace('~','~~').replace("'","~'")+"'|\n"
def aquas(s):
    assert '"' not in s
    return '"'+s+'"\n'
def storm(s):
    return "print('"+s.replace('\\','\\\\').replace("'","\\'").replace('"',r'\x22').replace('\n',r'\n').replace('\r',r'\r')+"', end='')\n"
wrap={'allchar':allchar,'aquas':aquas,'stormlang':storm}
labels={'allchar':['AllChar','Three stack arithmetic subset / CPython WASI'],
        'aquas':['Aquas','Variables and conditional jumps / CPython WASI'],
        'stormlang':['StormLang','Scalar expressions and parallel assignment / CPython WASI']}
def register(reg):
    controls={
    'allchar':[('D5*"','A'),('5!:.t6t7.ut8.','12078'),("4:*. 'hi~'!'", "16hi'!")],
    'aquas':[('GETVAR(i)Changeby {+6}GETVAR(j)Changeby {+7}Changeby {*`i`};','42'),
             ('GETVAR(i)#0-->Changeby {+1};If [`i`<3]#1#1-TRUE-->#0#1-FALSE','123'),
             ('GETVAR(n)Changeby {+8}If [`n`%2=0]#1#1-NO"odd"#1-YES"even"','even')],
    'stormlang':[('var int a = 2\nvar int b = 3\na, b = b, a\nprint(a ^ b)','9\n'),
                 ('var n = parseInt("65")\nputchar(n + 1)','B'),("print(6 * 7, end='!')",'42!')]}
    for name,f in wrap.items():
        src="ABC\n'~ XYZ"
        reg(name,'python',['-B','/tools/orbit45a/'+('storm' if name=='stormlang' else name)+'.py'],
            controls[name]+[(f(src),src)],'esolangs.org/wiki/'+labels[name][0])

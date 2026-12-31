import re

def lines(s):
    assert s.endswith('\n') and s.isascii() and '\r' not in s
    return s[:-1].split('\n')

def magik(s):
    return '_block\n'+''.join('  write("'+x.replace('"','" + 34.as_character() + "')+'")\n' for x in lines(s))+'_endblock\n$\n'

def basicx(s):
    return 'Sub Main()\n'+''.join('Debug.Print "'+x.replace('"','" & Chr(34) & "')+'"\n' for x in lines(s))+'End Sub\n'

def xsharp(s):
    out=['FUNCTION Start() AS VOID']
    for x in lines(s):
        for k,part in enumerate(re.split(r"""(["'\[\]])""",x)):
            if not part:continue
            expr="System.Convert.ToChar("+str(ord(part))+")" if k%2 else "'"+part+"'"
            out.append('System.Console.Write('+expr+')')
        out.append('System.Console.WriteLine()')
    return '\n'.join(out)+'\nRETURN\n'

def pliant(s):
    assert not any(c in s for c in '"[]')
    return ''.join('console "'+x+'" eol\n' for x in lines(s))

wrap={'magik':magik,'basicx':basicx,'xsharp':xsharp,'pliant':pliant}
labels={'magik':['Magik','Smallworld Magik block and range subset / CPython WASI'],
        'basicx':['BasicX','BasicX Main and debug console subset / CPython WASI'],
        'xsharp':['xsharp','X# VO dialect Start and console subset / CPython WASI'],
        'pliant':['pliant','Pliant typed locals and console subset / CPython WASI']}
controls={
'magik':[('_block\n_local a << 6\na << a * 7\nwrite(a)\n_endblock\n$','42\n'),
         ('_block\n_local s << "Hi"\nwrite(s + 33.as_character())\n_endblock\n$','Hi!\n'),
         ('_block\n_for i _over range(1,3)\n_loop\nwrite(i)\n_endloop\n_endblock\n$','1\n2\n3\n')],
'basicx':[('Sub Main()\nDim x As Integer\nx = 6 * 7\nDebug.Print "answer=" & CStr(x)\nEnd Sub','answer=42\n'),
          ('Sub Main()\nDim n As Byte\nn = 65\nDebug.Print Chr(n) & Chr(n + 1)\nEnd Sub','AB\n')],
'xsharp':[('FUNCTION Start() AS VOID\nLOCAL n AS INT\nn := 7\nSystem.Console.WriteLine(n * 6)\nRETURN','42\n'),
          ('FUNCTION Start() AS VOID\nLOCAL c AS STRING\nc := "hello"\nSystem.Console.Write(c + "!")\nRETURN','hello!')],
'pliant':[('var Int k\nk := 7\nconsole k * 6 eol','42\n'),
          ('var Int i\nfor i 1 3\n  console i * i " "','1 4 9 '),
          ('console "A" eol "B"','A\nB')]}
bad={'magik':'_block\nwrite(missing)\n_endblock\n$','basicx':'Sub Main()\nDebug.Print CStr(missing)\nEnd Sub',
     'xsharp':'FUNCTION Start() AS VOID\nSystem.Console.Write(missing)\nRETURN','pliant':'console missing'}
refs={'magik':'en.wikipedia.org/wiki/Magik_(programming_language)','basicx':'maxbotix.com/blogs/blog/sensor-code-examples',
      'xsharp':'docs.xsharp.it/doku.php?do=&id=using','pliant':'www.ntecs.de/examples/lang/html/pliant.en.html'}
def register(reg):
    for n in wrap:
        reg(n,'python',['-B','/tools/pulse39a/'+n+'.py'],controls[n],refs[n])

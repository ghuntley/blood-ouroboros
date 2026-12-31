def main(body):return 'func Main()\n{\n'+body+'\n}\n'
def zsharp(s):
    assert s.endswith('\n') and all(c not in s for c in ('"','\\','\r'))
    return main('\n'.join('Printl("'+line+'")' for line in s[:-1].split('\n')))
labels={'zsharp':['Z Sharp','Sam-astro Z-Sharp procedural subset / CPython WASI']}
wrap={'zsharp':zsharp}
def register(reg):
    reg('zsharp','python',['-B','/tools/pulse03d/z.py'],[
      (main('int i = 3\nwhile i > 0\n{\nPrintl(i)\ni -= 1\n}'),'3\n2\n1\n'),
      (main('int result = Mul(6, 7)\nPrintl(result)')+'func Mul(a, b)\n{\nreturn a * b\n}\n','42\n'),
      (main('string s = "r"\nif s == "r"\n{\nPrintl(s + " is r")\n}'),'r is r\n'),
      (main('int x = 11\nx /= 2\nPrintl(x)'),'5\n'),
      (zsharp('Hello\nAgain\n'),'Hello\nAgain\n')],'github.com/sam-astro/Z-Sharp/tree/a484bdc941bfc91dff5ba22c79cae6b7cbbd7576')

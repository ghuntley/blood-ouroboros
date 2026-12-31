from json import dumps
def main(expr):
 return 'func main() -> int:\n    print('+expr+')\n    return 0\n'
def jayd(s):
 assert s.endswith('\n')
 return main(dumps(s[:-1],ensure_ascii=False))
wrap={'jayd':jayd}
labels={'jayd':['Jayd','mostafaamer1234/jayd-lang']}
def register(reg):
 reg('jayd','python',['-B','/tools/pyilo/run.py'],[(main('6*7'),'42\n'),(jayd('a"b c\nd\n'),'a"b c\nd\n')],'github.com/mostafaamer1234/jayd-lang')

from json import dumps
def locus(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'def main() -> Unit\n  effects [console]\nbody\n  print('+dumps(s,ensure_ascii=False)+')\nend main\n'
wrap={'locus':locus}
labels={'locus':['Locus','raistlin7447/locus']}
def register(reg):
 reg('locus',"teamrustka",[],[('def main() -> Unit\n  effects [console]\nbody\n  print(6 * 7)\nend main', '42\n'), ('def main() -> Unit\n  effects [console]\nbody\n  print("Hi")\nend main', 'Hi\n'), ('def main() -> Unit\n  effects [console]\nbody\n  print("a\\nb")\nend main', 'a\nb\n')],'github.com/raistlin7447/locus')

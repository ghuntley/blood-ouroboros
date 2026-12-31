import json
def main(expr):
 return 'module "core:main"; import "core:io"; public function main(): int{'+expr+';return 0;}\n'
def nano(s):return main('io.printString('+json.dumps(s,ensure_ascii=False)+')')
wrap={'cnano':nano}
labels={'cnano':['NANO','Mega-Blaster-Code/Nano-Compiler']}
def register(reg):
 reg('cnano','lua',['/tools/teamluauu/cnano.lua'],[(main('io.printInt(6 * 7)'),'42'),(main('var x = 12; io.printInt(x + 1)'),'13'),(nano('a"b\'c\n'),'a"b\'c\n')],'github.com/Mega-Blaster-Code/Nano-Compiler')

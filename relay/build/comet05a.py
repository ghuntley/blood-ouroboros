def main(body):
 return 'import "/main_wrapper.iu"\nimport "/stdout_ext.iu"\npretty_main {\n'+body+'\nreturn 0;\n}\n'
def encode(s):
 t=s.translate({34:'\\"',92:'\\\\',10:'\\n',9:'\\t',13:'\\r'})
 return main('ust::stdout_print("'+t+'");')
wrap={'uuml':encode}
labels={'uuml':['Ü','Sequential Ü pretty_main and functions subset / Python WASI']}
controls=[
 (main('var u32 mut a = 6u; a = a * 7u; ust::stdout_print_line(a);'),'42\n'),
 (main('auto mut total = 0u; for(auto mut i = 1u; i < 6u; ++i) {total = total + i;} ust::stdout_print_line("total=",total);'),'total=15\n'),
 (main('Show(6u, 7u);')+'fn Show(u32 a, u32 b) {ust::stdout_print_line(a, " x ", b, " = ", a*b);}\n','6 x 7 = 42\n'),
 (encode('Ü "hey"\\n\n$\t'), 'Ü "hey"\\n\n$\t')]
def register(reg):
 reg('uuml','python',['-B','/tools/comet05a/umlaut.py'],controls,'github.com/Panzerschrek/U-00DC-Sprache/tree/9c0ffb33c6bb24e44131be675ec2c629cadc4675')

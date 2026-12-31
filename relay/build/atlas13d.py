import json
def programa(s):
    return 'programa { funcao inicio() { '+s+' } }\n'
def portugol(s):
    return programa('cadeia mensagem = '+json.dumps(s,ensure_ascii=False)+' escreva(mensagem)')
wrap={'portugol':portugol}
labels={'portugol':['Portugol','Independent Portugol Studio numeric and text subset / QuickJS']}
def register(reg):
    reg('portugol','qjs',['--std','--script','/tools/atlas13d.js'],[
        (programa('inteiro n = 7 inteiro produto = n * 6 escreva(produto)'),'42'),
        (programa('inteiro i = 4 enquanto (i > 0) { escreva(i) i = i - 1 }'),'4321'),
        (programa('inteiro n = 19 se (n % 2 == 0) { escreva("par") } senao { escreva("impar") }'),'impar'),
        (programa('inteiro x = 5 inteiro fat = 1 faca { fat = fat * x x = x - 1 } enquanto (x > 1) escreva("5! = ", fat)'),'5! = 120'),
        (portugol('Olá! "x"\\\nworld!'),'Olá! "x"\\\nworld!')],'github.com/UNIVALI-LITE/Portugol-Studio')

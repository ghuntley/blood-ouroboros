def encode(s):
    return 'printf "%s" @"'+s.replace('"','""')+'"\n'
wrap={'fsharp':encode}
labels={'fsharp':['F Sharp','F# curried functions and expressions / CPython WASI']}
tests=[
 ('let plus a b = a + b\nlet add4 = plus 4\nprintfn "%d" (add4 38)','42\n'),
 ('let rec f n = if n = 0 then 1 else n * f (n - 1)\nprintf "%d" (f 6)','720'),
 ('let twice x = x * 2\n21 |> twice |> printfn "%d"','42\n'),
 ('let word = "ab" + "cd"\nprintf "%s:%d" word (String.length word)','abcd:4'),
 ('printfn "%d" ((-7) / 3)','-2\n'),
 ('let f x = if x > 0 then "warm" else "cold"\nprintf "%s" (f 1)','warm'),
 (encode('A" \n@"B"\\C'),'A" \n@"B"\\C')]
def register(reg):
    reg('fsharp','python',['-B','/tools/nova28c/fsharp.py'],tests,'rosettacode.org/w/index.php?title=Category:F_Sharp&oldid=397279')
bad=['let x = 2 +','printf "%d" "oops"','let f x = if 3 then x else 0\nf 1']

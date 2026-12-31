import re
def vdf(s):
    def lit(v):
        return '"'+v+'"' if v[0] not in '"\r\n\x00' else '(Character('+str(ord(v))+'))'
    return 'Direct_Output "relay.txt"\nWrite '+' '.join(lit(v) for v in re.findall('[^"\r\n\x00]+|["\r\n\x00]',s))+'\nClose_Output\n'
wrap={'visualdataflex':vdf}
labels={'visualdataflex':['Visual DataFlex','Local DataFlex console file and counted-loop subset / CPython WASI']}
tests=[
 ('Direct_Output "relay.txt"\nInteger i\nFor i From 65 To 67\nWrite (Character(i))\nLoop\nClose_Output\n','ABC'),
 ('Direct_Output "relay.txt"\nInteger x\nMove 2 to x\nAdd 5 to x\nWrite (x*6)\nClose_Output\n','42'),
 ('Direct_Output "relay.txt"\nString s\nMove "ab" To s\nWrite (s+s) (Character(10))\nClose_Output\n','abab\n'),
 (vdf('A"\nB\\C'),'A"\nB\\C')]
def register(reg):
    reg('visualdataflex','python',['-B','/tools/atlas40c.py'],tests,'docs.dataflex.dev/LanguageReference/Write_Command/')

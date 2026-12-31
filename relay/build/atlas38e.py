def encode(s):
 assert s.endswith('\n') and s.isascii() and '\r' not in s and '\0' not in s
 return 'Message("'+s[:-1].replace('"','""').replace('\n','\n|')+'");\n'
wrap={'onecbsl':encode}
labels={'onecbsl':['1C','1C Enterprise language console profile / CPython WASI']}
def register(reg):
 reg('onecbsl','python',['-B','/tools/atlas38e/bsl.py'],[
 ('s = "abcDEF"; Message(Mid(s, 2, 3) + Right(s, 1));','bcDF\n'),
 ('total = 0; For i = 1 To 6 Do total = total + i * 2; EndDo; Message(total);','42\n'),
 ('Текст = "Корова"; Сообщить(Сред(Текст, 2, 3));','оро\n'),
 ('s = "a""b"; Message(StrLen(s)); Message(Left(s,1) + Chars.LF + Right(s,1));','3\na\nb\n'),
 (encode('x"y\n|bravo\n\n'),'x"y\n|bravo\n\n')],
 '1c-dn.com/library/tutorials/1c_enterprise_developer_guide_8_3_27/')

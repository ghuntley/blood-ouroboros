header='IDENTIFICATION DIVISION.\nPROGRAM-ID. RELAY.\nDATA DIVISION.\nWORKING-STORAGE SECTION.\n'
def cobol(s):
 assert s.endswith('\n') and '\r' not in s
 return header+'PROCEDURE DIVISION.\nMAIN.\n'+''.join('    DISPLAY "'+l.replace('"','""')+'".\n' for l in s[:-1].split('\n'))+'    STOP RUN.\n'
wrap={'cobol':cobol}
labels={'cobol':['COBOL','cobrun (COBOL-85 core subset)']}
def register(reg):
 reg('cobol','python',['-B','/tools/worldpya/run.py'],[
 (header+'01 PRICE PIC 9(2) VALUE 25.\n01 COST-AMT PIC 9(3)V99.\nPROCEDURE DIVISION.\nMAIN.\n    COMPUTE COST-AMT ROUNDED = PRICE / 3.\n    DISPLAY COST-AMT.\n    STOP RUN.\n','8.33\n'),
 (header+'01 CNT PIC 9(2) VALUE 0.\nPROCEDURE DIVISION.\nMAIN.\n    PERFORM 6 TIMES\n        ADD 7 TO CNT\n    END-PERFORM.\n    DISPLAY CNT.\n    STOP RUN.\n','42\n'),
 (cobol('He said "hello".\nA B\n'),'He said "hello".\nA B\n')
 ],'github.com/maxico714/cobrun')

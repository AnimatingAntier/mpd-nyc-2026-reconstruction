from pathlib import Path
import sys,os,traceback
ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'studio'))
try:
    import runenv,panel
    panel.run()
except Exception:
    file=ROOT/'delivery'/'panel_error.log'
    file.parent.mkdir(exist_ok=True)
    file.write_text(traceback.format_exc(),encoding='utf-8')
    import tkinter as tk
    r=tk.Tk();r.title('NYC 26');r.configure(bg='#131719')
    tk.Label(r,text='调整台启动失败\n\n'+traceback.format_exc().splitlines()[-1]+'\n\n请在工程目录运行 nyc.cmd doctor 检查环境。\n'+str(file),
            wraplength=560,justify='left',bg='#131719',fg='white',font=('Microsoft YaHei UI',11),padx=26,pady=26).pack()
    r.mainloop()

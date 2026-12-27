"""Task window for the local inspector. Only starts a task after an explicit click.
No shell, sound device, external URL, file chooser or OS notifications.
"""
from runenv import *
from pathlib import Path
from changes import stamp
import queue,time,subprocess,threading,tkinter as tk
def tasks(n,local):
    options=[]
    def add(title,cmd,note,start):
        options.append((title,cmd,note,start))
    if int(n)<49:
        add(f'重渲第 {local} 帧',['bake',n,str(local)],
            '请先在 Blender 保存工程。只更新本镜这一帧的三维缓存。适合检查模型、相机和灯光。','重渲这一帧')
        add('重渲整镜',['bake',n],
            '请先在 Blender 保存工程。将用本镜工程替换整镜的三维缓存和投影数据。烟雾的喷口如有移动，还要重算流体。','更新整镜缓存')
    if 0<int(n)<49:
        add('仅更新投影',['meta',n],
            '读取本镜保存的三维锚点、特效和曝光属性，替换本镜的投影数据。模型、灯光或相机变动，请选重渲。','更新整镜投影')
    if n in ('07','08','09','21','39','40','41','42','45'):
        chapter='07、08、09' if n in ('07','08','09') else '39、40' if n in ('39','40') else n
        add('重算流体',['flow',n],
            f'先更新已修改喷口所在镜头的投影。本次将重算并替换第 {chapter} 镜的体积缓存，包含共用同一模拟的相邻镜头。','重算烟雾缓存')
    add('检查工程',['doctor'],'检查运行环境、三维文件、动画参数和四组样例。此操作只读取工程文件。','开始检查')
    add('重新混音',['remix'],
        '按 audio / levels.json 的设置重新混合七条分轨，并更新混音母带。全程离线计算，不播放声音。','更新混音母带')
    add('导出全片 4K',['export'],
        '按已保存的设置和现有缓存重新输出 3840 × 2160 的 HEVC 10-bit MP4。请先更新改动过的模型或流体。新文件存入 delivery，原交付成片保留。','导出到新文件')
    return options
def run(argv,events,log):
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUNBUFFERED='1',PYTHONUTF8='1')
    flags=getattr(subprocess,'CREATE_NO_WINDOW',0)
    try:
        log.parent.mkdir(exist_ok=True,parents=True)
        cmd=[str(python()),'-B','-u','-X','utf8',str(STUDIO/'project.py'),*map(str,argv)]
        with log.open('w',encoding='utf8') as fd:
            fd.write(subprocess.list2cmdline(cmd)+'\n')
            with subprocess.Popen(cmd,creationflags=flags,stdin=subprocess.DEVNULL,cwd=str(ART),
                  stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf8',errors='replace',env=env) as process:
                for line in process.stdout:
                    fd.write(line);fd.flush()
                    if line.strip():events.put(('log',line.strip()))
                events.put(('end',process.wait()))
    except Exception as e:
        events.put(('log',str(e)));events.put(('end',-1))
def dialog(ui,test=False):
    from panel import label,button,region,select,choices,font,INK,MINT,SOFT,DIM,EDGE,PANE,BG,WELL,ALERT
    current=getattr(ui,'jobs',None)
    if current and current.winfo_exists():
        if not test:current.deiconify();current.lift()
        return current
    n=ui.n;local=ui.k-ui.lo+1
    options=tasks(n,local)
    w=tk.Toplevel(ui.root);w.withdraw()
    ui.jobs=w;w.busy=False
    w.configure(bg=BG);w.title('NYC 26   /   重渲与导出')
    w.transient(ui.root);w.resizable(True,True);w.minsize(708,462)
    x=ui.root.winfo_rootx()+max(2,(ui.root.winfo_width()-780)//2)
    y=ui.root.winfo_rooty()+max(2,(ui.root.winfo_height()-536)//2)
    w.geometry(f'780x536+{x}+{y}')
    top=region(w,BG);top.pack(fill='x',padx=20,pady=(17,13))
    label(top,'重渲与导出',18,INK,True).pack(side='left')
    label(top,f'{n}   /   第 {local} 帧     ·     {ui.name}',13,MINT).pack(side='right')
    outer=region(w);outer.pack(fill='both',expand=True,padx=18)
    left=region(outer);left.pack(side='left',fill='y',padx=(9,0),pady=9)
    box,items=choices(left,9);items.configure(width=17,selectborderwidth=6)
    box.pack(fill='y',expand=True)
    for name,_,_,_ in options:items.insert('end','  '+name)
    select(items);w.list=items
    right=region(outer);right.pack(side='left',expand=True,fill='both',padx=17,pady=14)
    name=label(right,'',16,MINT,True);name.pack(fill='x',pady=(0,9))
    note=label(right,'',13,SOFT,wraplength=474,justify='left',height=4)
    note.pack(fill='x',pady=(0,10))
    right.bind('<Configure>',lambda e:note.config(wraplength=max(332,e.width-10)))
    console=tk.Text(right,height=7,width=29,font=font(13,False,'Consolas'),bg=BG,fg=INK,bd=0,highlightthickness=0,wrap='char',padx=11,pady=9,spacing1=2,state='disabled')
    console.pack(fill='both',expand=True)
    low=region(w,BG);low.pack(fill='x',padx=19,pady=(13,17))
    status=label(low,'',12,SOFT);status.pack(side='left')
    events=queue.Queue()
    def close():
        if w.busy:return
        w.grab_release();w.destroy();ui.jobs=None
    def log(s,clear=False):
        console.configure(state='normal')
        if clear:console.delete('1.0','end')
        if s:console.insert('end',s+'\n')
        console.see('end');console.configure(state='disabled')
    def chosen(event=None):
        if w.busy or not items.curselection():return
        title,cmd,explain,verb=options[items.curselection()[0]]
        w.action=cmd;name.config(text=title);note.config(text=explain)
        issue=ui.store.dirty and cmd[0]!='doctor'
        status.config(text='请关闭窗口并先按 Ctrl S 保存调整。' if issue else '待启动     /     仅在本机运行',fg=ALERT if issue else SOFT)
        go.config(text=verb,state='disabled' if issue else 'normal')
        log('nyc.cmd '+' '.join(cmd)+(' --out delivery/NYC_4K_<日期时间>.mp4' if cmd[0]=='export' else ''),True)
    def collect():
        t=int(time.monotonic()-w.start)
        status.config(text=f'正在处理    /    {t//3600:02d}:{t//60%60:02d}:{t%60:02d}',fg=MINT)
        while True:
            try:kind,v=events.get_nowait()
            except queue.Empty:break
            if kind=='log':log(v);continue
            w.busy=False;items.config(state='normal');leave.config(state='normal')
            success=v==0;w.result=v
            status.config(text='已完成' if success else '未完成，请检查日志',fg=MINT if success else ALERT)
            go.config(state='normal');log('日志    '+str(w.path))
            if success:
                ui.tell('本地任务已完成。日志保存在 delivery / logs。')
                if w.action[0] in ('bake','meta','flow'):ui.jump(ui.k,True)
                if w.action[0]=='export':log('输出    '+str(w.output))
            return
        w.after(300,collect)
    def launch():
        if w.busy or (ui.store.dirty and w.action[0]!='doctor'):return
        args=list(w.action);tag=stamp()
        if args[0]=='export':
            w.output=ART/'delivery'/('NYC_4K_'+tag+'.mp4')
            args+=['--out',str(w.output)]
        w.path=ART/'delivery'/'logs'/(tag+'_'+args[0]+'.txt')
        go.config(state='disabled');leave.config(state='disabled');items.configure(state='disabled')
        w.busy=True;w.start=time.monotonic();log('正在启动本地任务…',True)
        threading.Thread(target=run,args=(args,events,w.path),daemon=True).start()
        w.after(80,collect)
    go=button(low,'运行',launch,True);go.pack(side='right');w.go=go
    leave=button(low,'返回',close);leave.pack(side='right',padx=9)
    button(low,'输出目录',lambda:ui.open_folder(ART/'delivery')).pack(side='right')
    items.bind('<<ListboxSelect>>',chosen);w.choose=chosen
    w.protocol('WM_DELETE_WINDOW',close);w.bind('<Escape>',lambda e:close())
    chosen()
    if not test:w.deiconify();w.grab_set();w.focus_set()
    return w

"""Search the per-shot Blender object indices and jump to a specific 3D object."""
from runenv import *
import gzip,json,subprocess,threading,queue,re
import tkinter as tk
from pathlib import Path
from changes import KINDS
TYPES={'MESH':'网格','EMPTY':'空物体','CURVE':'曲线','FONT':'文字','LIGHT':'灯光','CAMERA':'相机','SURFACE':'曲面','ARMATURE':'骨架'}
def flat(x):return ' '.join(x.split())
def record_path(n):return ART/'manifest'/'objects'/(n+'.json.gz')
def read_index(n):
    data=json.loads(gzip.decompress(record_path(n).read_bytes()))
    if data.get('shot')!=n or data.get('version')!=1:raise ValueError('清单版本不符')
    return data
def catalogue(n):
    doc=read_index(n);rows=doc['objects'];names={r[0]:i for i,r in enumerate(rows)}
    children=[[] for r in rows];terms=[]
    for i,r in enumerate(rows):
        j=r[2]
        if j>=0:children[j].append(i)
        terms.append(flat(' '.join([r[0],r[1],TYPES.get(r[1],''),rows[j][0] if j>=0 else '',*r[3],r[4],*r[6],r[7],KINDS.get(r[7],''),r[10]])).casefold())
    file=scene_file(n)
    s=file.stat()
    stale=(s.st_size!=doc['size'] or s.st_mtime_ns!=doc['saved'])
    if stale and s.st_size==doc['size'] and doc.get('sha256'):
        import hashlib
        with file.open('rb') as stream:
            stale=hashlib.file_digest(stream,'sha256').hexdigest()!=doc['sha256']
    return rows,names,children,terms,stale
def launch(n,local,obj):
    cmd=[BL,'-noaudio',str(scene_file(n)),'-P',str(STUDIO/'locate.py'),'--',str(local),obj]
    return subprocess.Popen(cmd)
def update(n,events):
    try:
        cmd=[BL,'-b','--factory-startup','-noaudio',str(scene_file(n)),'--python-exit-code','1',
             '-P',str(STUDIO/'inventory.py'),'--',n,str(ART/'manifest')]
        p=subprocess.run(cmd,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),stdin=subprocess.DEVNULL,
              stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
        if p.returncode:raise RuntimeError(p.stdout.strip()[-370:])
        events.put((True,''))
    except Exception as exc:events.put((False,str(exc)))
class Browser:
    def __init__(self,ui,test=False):
        from panel import region,label,button,choices,combo,field,font,select,BG,MINT,WELL,INK,DIM,SOFT,ALERT,PANE
        self.ui=ui;self.test=test;self.select=select;self.n=ui.n;self.local=ui.k-ui.lo+1
        self.busy=False;self.suppress=False;self.choice=-1;self.selected=[];self.active_children=-1
        self.rows=[];self.names={};self.children=[];self.terms=[];self.stale=False
        self.events=queue.Queue();self.expected=ui.obj
        self.query=tk.StringVar(master=ui.root)
        w=self.w=tk.Toplevel(ui.root);w.withdraw()
        w.title('NYC 26   /   三维物体');w.transient(ui.root);w.configure(bg=BG)
        w.minsize(810,520)
        width=min(1090,ui.root.winfo_screenwidth()-60);height=min(655,ui.root.winfo_screenheight()-95)
        x=max(0,min(ui.root.winfo_screenwidth()-width,ui.root.winfo_rootx()+max(6,(ui.root.winfo_width()-width)//2)))
        y=max(0,min(ui.root.winfo_screenheight()-height-48,ui.root.winfo_rooty()+max(6,(ui.root.winfo_height()-height)//2)))
        w.geometry(f'{width}x{height}+{x}+{y}')
        head=region(w,BG);head.pack(fill='x',padx=18,pady=(15,12))
        label(head,'三维物体',19,MINT,True).pack(side='left')
        self.summary=label(head,'',12,SOFT);self.summary.pack(side='right')
        body=region(w);body.pack(fill='both',expand=True,padx=17)
        body.columnconfigure(0,weight=5,minsize=365);body.columnconfigure(1,weight=4,minsize=327);body.rowconfigure(0,weight=1)
        left=region(body);left.grid(row=0,column=0,sticky='nsew',padx=(12,8),pady=12)
        toolbar=region(left);toolbar.pack(fill='x')
        button(toolbar,'全部',self.reset).pack(side='right',padx=(6,0))
        self.filters=[('全部类型',''),('有动画','animated'),('特效锚点','fx'),('有子物体','parent'),('共用数据','linked')]+[(v,k) for k,v in TYPES.items()]
        self.kind=combo(toolbar,[v[0] for v in self.filters]);self.kind.configure(width=9);self.kind.pack(side='right',padx=(6,0))
        self.kind.bind('<<ComboboxSelected>>',lambda e:self.refresh())
        self.entry=field(toolbar,self.query);self.entry.pack(side='left',fill='x',expand=True,ipady=5)
        self.hit=label(left,'',12,SOFT);self.hit.pack(fill='x',pady=(8,5))
        box,self.list=choices(left,10);box.pack(fill='both',expand=True);self.list.bind('<<ListboxSelect>>',self.pick)
        self.query.trace_add('write',lambda *_:self.refresh())
        label(left,'搜索物体、直接父级、集合、网格、材质或文字。',12,DIM).pack(fill='x',pady=(7,0))
        self.right=region(body,BG);self.right.grid(row=0,column=1,sticky='nsew',padx=(6,12),pady=12)
        top=region(self.right,BG);top.pack(fill='x',padx=14,pady=(14,10))
        self.title=label(top,'',16,MINT,True,wraplength=311,justify='left');self.title.pack(fill='x')
        self.type=label(top,'',12,SOFT);self.type.pack(fill='x',pady=(7,0))
        self.meta=tk.Text(self.right,width=27,height=7,relief='flat',bd=0,font=font(13),highlightthickness=0,
            bg=BG,fg=INK,padx=13,pady=5,wrap='char',spacing1=3,spacing3=2,state='disabled')
        self.meta.pack(fill='both',expand=True)
        label(self.right,'点选列表项目，进入父物体或子物体',12,DIM).pack(fill='x',padx=13,pady=(6,5))
        box,self.family=choices(self.right,4);box.pack(fill='x',padx=11,pady=(0,9))
        self.family.configure(bg=PANE,font=font(12));self.family.bind('<<ListboxSelect>>',self.family_pick)
        self.back=button(self.right,'在调整台定位此特效',self.link_layer)
        self.back.pack(fill='x',padx=13,pady=(0,14))
        end=region(w,BG);end.pack(fill='x',padx=17,pady=(11,15))
        self.open_btn=button(end,'选中并打开 Blender',self.open,True);self.open_btn.pack(side='right')
        self.leave=button(end,'返回',self.close);self.leave.pack(side='right',padx=8)
        self.rescan=button(end,'刷新物体表',self.update);self.rescan.pack(side='right')
        self.note=label(end,'',12,SOFT,wraplength=435,justify='left');self.note.pack(side='left',fill='x',expand=True)
        self.alert=ALERT;self.soft=SOFT
        w.bind('<Escape>',lambda e:self.close())
        w.protocol('WM_DELETE_WINDOW',self.close)
        self.load(self.expected)
        if not test:w.deiconify();w.grab_set();self.entry.focus_set()
    def message(self,s,err=False):self.note.config(text=s[:120],fg=self.alert if err else self.soft)
    def load(self,name):
        try:self.rows,self.names,self.children,self.terms,self.stale=catalogue(self.n)
        except (ValueError,KeyError,EOFError,OSError) as e:
            self.message('请刷新物体表。  '+str(e),True);self.open_btn.configure(state='disabled');return
        self.summary.config(text=f'{self.n}    /    {self.ui.name}       ·       第 {self.local} 帧       ·       {len(self.rows):,} 个对象')
        if self.stale:self.message('场景已重新保存。刷新物体表后再定位新增或改名的物体。',True)
        else:self.message('选择物体后，可以在 Blender 中修改形状、材质和动画。')
        self.reset(self.names.get(name,0))
    def reset(self,idx=None):
        self.suppress=True;self.kind.current(0);self.query.set('');self.suppress=False
        self.refresh(idx)
    def refresh(self,idx=None):
        if self.suppress:return
        match=self.filters[self.kind.current()][1]
        words=self.query.get().casefold().split()
        def ok(i):
            row=self.rows[i]
            if match and not (match==row[1] or match=='animated' and row[8] or match=='fx' and row[7] or
                         match=='parent' and self.children[i] or match=='linked' and row[5]>1):return False
            return all(w in self.terms[i] for w in words)
        self.selected=[i for i in range(len(self.rows)) if ok(i)]
        self.hit.config(text=f'{len(self.selected):,} / {len(self.rows):,}     ·     类型与物体名')
        self.list.delete(0,'end')
        names=['  '+TYPES.get(self.rows[i][1],self.rows[i][1])+'    /    '+flat(self.rows[i][0]) for i in self.selected]
        if names:self.list.insert('end',*names)
        if idx is None:idx=self.choice
        self.select(self.list,self.selected.index(idx) if idx in self.selected else 0)
        self.pick()
    def pick(self,event=None):
        self.family.delete(0,'end');self.relatives=[]
        selected=self.list.curselection()
        if not selected or not self.selected:
            self.choice=-1;self.title.config(text='没有符合条件的物体');self.type.config(text='');self.show('')
            self.back.config(state='disabled');self.open_btn.config(state='disabled');return
        i=self.choice=self.selected[selected[0]]
        name,kind,parent,groups,data,users,mats,fx,anim,polys,body=self.rows[i]
        self.title.config(text=flat(name))
        typ=[TYPES.get(kind,kind)]
        if anim:typ.append('有动画')
        if fx:typ.append(KINDS.get(fx,fx))
        if polys:typ.append(f'{polys:,} 面')
        self.type.config(text='    /    '.join(typ))
        lines=[]
        if groups:lines.append('集合　'+'，'.join(flat(g) for g in groups))
        if data:lines.append('数据　'+flat(data))
        if body:lines.append('文字　'+flat(body))
        if mats:lines.append('材质　'+'，'.join(flat(s) for s in mats))
        if users>1:lines.append(f'共用　{users:,} 个对象引用同一数据块。只改此物体的几何时，先复制为单用户。')
        if parent>=0:
            lines.append('父级　'+flat(self.rows[parent][0]))
            self.relatives.append(parent);self.family.insert('end',' ↑    '+flat(self.rows[parent][0]))
        if self.children[i]:
            lines.append(f'下级　{len(self.children[i]):,} 个直接子物体')
            self.relatives.extend(self.children[i])
            self.family.insert('end',*[' ↓    '+flat(self.rows[z][0]) for z in self.children[i]])
        else:lines.append('此物体没有直接子物体。')
        self.show('\n'.join(lines))
        self.open_btn.config(state='normal' if not self.busy else 'disabled')
        self.back.config(state='normal' if name in self.ui.objs and not self.busy else 'disabled')
    def show(self,text):
        self.meta.config(state='normal');self.meta.delete('1.0','end');self.meta.insert('end',text);self.meta.config(state='disabled')
    def family_pick(self,event=None):
        j=self.family.curselection()
        if not j or j[0]>=len(self.relatives):return
        self.reset(self.relatives[j[0]])
    def link_layer(self):
        if self.choice<0 or self.busy:return
        name=self.rows[self.choice][0];ui=self.ui
        if name not in ui.objs:return
        self.close();ui.query.set('');ui.obj=name;ui.filter_layers()
    def open(self):
        if self.choice<0 or self.busy or self.test:return
        try:
            obj=self.rows[self.choice][0]
            launch(self.n,self.local,obj)
            self.ui.tell('已请求 Blender 定位    '+obj);self.close()
        except OSError as e:self.message(str(e),True)
    def update(self):
        if self.busy:return
        self.expected=self.rows[self.choice][0] if self.choice>=0 else ''
        self.busy=True
        for b in (self.open_btn,self.rescan,self.leave,self.back):b.configure(state='disabled')
        self.message('正在后台只读检查保存过的 Blender 场景…')
        threading.Thread(target=update,args=(self.n,self.events),daemon=True).start()
        self.w.after(150,self.poll)
    def poll(self):
        try:ok,s=self.events.get_nowait()
        except queue.Empty:self.w.after(150,self.poll);return
        self.busy=False;self.leave.configure(state='normal');self.rescan.configure(state='normal')
        if not ok:self.message(s,True);self.pick()
        else:self.load(self.expected)
    def close(self):
        if not self.busy:self.w.grab_release();self.w.destroy();self.ui.jobs=None
def dialog(ui,test=False):
    existing=getattr(ui,'jobs',None)
    if existing and existing.winfo_exists():existing.lift();return
    if int(ui.n)>48:return
    obj=Browser(ui,test)
    ui.jobs=obj.w
    return obj

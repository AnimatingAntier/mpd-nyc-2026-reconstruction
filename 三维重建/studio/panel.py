"""Silent local shot inspector. No video player, web server or audio backend."""
from runenv import *
from changes import *
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import traceback,json,math,subprocess,threading
from PIL import Image,ImageTk
import cv2,numpy as np
import timeline,film,opening,cards,proofs
INK='#edf1ed';SOFT='#a8b4b4';DIM='#84928f';EDGE='#354044';PANE='#171d20';BG='#0d1113';WELL='#222b2e';MINT='#95ecc4';ALERT='#ff8d84'
FONT='Microsoft YaHei UI';MONO='Consolas'
def font(size=13,bold=False,f=FONT):return (f,-size,'bold' if bold else 'normal')
def region(parent,bg=PANE,**kw):return tk.Frame(parent,bg=bg,borderwidth=0,highlightthickness=0,**kw)
def label(p,t='',size=13,c=INK,bold=False,mono=False,**kw):
    return tk.Label(p,text=t,font=font(size,bold,MONO if mono else FONT),fg=c,bg=p.cget('bg'),bd=0,padx=0,pady=0,anchor='w',**kw)
def button(p,t,fn,primary=False,**kw):
    return tk.Button(p,text=t,command=fn,fg=(BG if primary else INK),bg=MINT if primary else WELL,
        activeforeground=BG,activebackground='#b3f7d8',relief='flat',cursor='hand2',font=font(13,True),bd=0,highlightthickness=0,padx=11,pady=6,**kw)
def field(p,v):
    return tk.Entry(p,textvariable=v,bg=BG,insertbackground=INK,fg=INK,font=font(14),bd=0,highlightthickness=1,highlightbackground=EDGE,highlightcolor=MINT,relief='flat')
def choices(p,n=5):
    box=region(p,BG);bar=ttk.Scrollbar(box,orient='vertical')
    lst=tk.Listbox(box,activestyle='none',font=font(14),width=12,height=n,exportselection=False,fg=INK,bg=BG,
            selectbackground='#22463d',selectforeground=MINT,bd=0,highlightthickness=0,yscrollcommand=bar.set,
            cursor='hand2',selectborderwidth=4)
    bar.config(command=lst.yview);bar.pack(side='right',fill='y')
    lst.pack(expand=True,fill='both',side='left')
    return box,lst
def select(lst,idx=0):
    lst.selection_clear(0,'end')
    if idx>=0 and lst.size():
        lst.selection_set(idx);lst.activate(idx);lst.see(idx)
def decimal(v):
    if type(v) is bool:return '1' if v else '0'
    if type(v) is float:return f'{v:.7f}'.rstrip('0').rstrip('.') or '0'
    return str(v)
def frame_image(k,cfg,full=False):
    """The reduced working preview and the full compositor take the same controls."""
    shot=ORDER[k];f=k-LEAD
    if full:a=timeline.active(k,cfg)
    elif shot=='00':a=opening.render(ART/'opening/renders',k+1,1,control=cue.title_control(k,cfg))[107:974]
    elif f>=1677:a=cards.frame(f,1440,cue.title_sheet(f,cfg))
    else:a=film.frame(ART/'renders'/shot/('F%04d.exr'%f),1440,settings=cfg)
    return Image.fromarray(np.uint8(np.clip(a*255.+.5,0.,255.)))
def save_view(k,cfg):
    n=ORDER[k];dst=ART/'delivery'/f'{n}_{k-CUT[n][0]+1:04d}_{stamp()}_4K.png'
    timeline.still(k,dst,cfg)
    return dst
def combo(p,items):
    a=ttk.Combobox(p,values=items,state='readonly',font=font(13),width=13)
    if items:a.current(0)
    return a
class Inspector:
    def __init__(self,root,path=DEFAULT,testing=False):
        self.root=root;self.testing=testing;self.store=Changes(path)
        self.pool=ThreadPoolExecutor(max_workers=1,thread_name_prefix='Image')
        self.image=None;self.showing='';self.preview_ticket=0;self.delayed=None;self.job=None;self.writing=None;self.closing=False
        self.n=None;self.k=-1;self.obj='';self.prop='';self.meta={};self.objs={};self.view_mode='adjust'
        self.search=tk.StringVar();self.query=tk.StringVar();self.value=tk.StringVar();self.scrub=tk.IntVar()
        self.slider=tk.DoubleVar();self.comparing=False;self.updating=False
        root.title('NYC 26     /     Astra6.3     •     镜头调整台')
        root.geometry(f'{min(1376,root.winfo_screenwidth()-42)}x{min(847,root.winfo_screenheight()-92)}')
        root.minsize(min(1090,root.winfo_screenwidth()-32),min(654,root.winfo_screenheight()-75));root.configure(bg=BG)
        try:root.tk.eval('rename bell {}; proc bell {args} {return}')
        except tk.TclError:pass
        root.option_add('*TCombobox*Listbox.background',WELL);root.option_add('*TCombobox*Listbox.foreground',INK)
        root.option_add('*TCombobox*Listbox.selectBackground',MINT);root.option_add('*TCombobox*Listbox.selectForeground',BG)
        root.option_add('*TCombobox*Listbox.font','{Microsoft YaHei UI} -13')
        style=ttk.Style(root);style.theme_use('clam')
        style.configure('TCombobox',foreground=INK,fieldbackground=BG,background=WELL,bordercolor=EDGE,arrowcolor=MINT,lightcolor=WELL,darkcolor=WELL,padding=5)
        style.map('TCombobox',fieldbackground=[('readonly',BG)],foreground=[('readonly',INK)],selectbackground=[('readonly',BG)],selectforeground=[('readonly',INK)])
        style.configure('Vertical.TScrollbar',background=EDGE,lightcolor=EDGE,darkcolor=EDGE,troughcolor=BG,bordercolor=BG,arrowcolor=SOFT,arrowsize=11)
        top=region(root,BG);top.pack(side='top',fill='x',padx=18,pady=(13,11))
        label(top,'NYC  /  26',22,MINT,True,True).pack(side='left')
        label(top,'   镜头调整台',17,INK,True).pack(side='left')
        label(top,'    ASTRA6.3    •    WORKPRINT    /    24 FPS',12,DIM,False,True).pack(side='left',padx=8)
        button(top,'保存设置   Ctrl S',self.save,True).pack(side='right')
        button(top,'撤销',self.undo).pack(side='right',padx=(6,8))
        button(top,'重载',self.reload).pack(side='right')
        self.dot=label(top,'已保存',12,SOFT);self.dot.pack(side='right',padx=14)
        self.foot=label(root,'',13,SOFT);self.foot.pack(side='bottom',fill='x',padx=19,pady=(9,12))
        main=region(root,BG);main.pack(expand=True,fill='both',padx=14)
        main.columnconfigure(0,minsize=204);main.columnconfigure(1,weight=1);main.columnconfigure(2,minsize=306)
        main.rowconfigure(0,weight=1)
        left=region(main);left.grid(row=0,column=0,sticky='nsew')
        label(left,'01   /   镜头',13,SOFT,True).pack(fill='x',padx=12,pady=(13,9))
        self.filter=field(left,self.search);self.filter.pack(fill='x',padx=10,ipady=5)
        label(left,'输入镜号或名称筛选',11,DIM).pack(fill='x',padx=11,pady=6)
        a,self.shots=choices(left,14);a.pack(expand=True,fill='both',padx=7,pady=(0,11))
        self.shots.bind('<<ListboxSelect>>',self.pick_shot)
        self.search.trace_add('write',lambda *_:self.filter_shots())
        center=region(main);center.grid(row=0,column=1,padx=9,sticky='nsew');self.middle=center
        head=region(center);head.pack(fill='x',padx=13,pady=(12,9))
        self.title=label(head,'',17,INK,True);self.title.pack(side='left')
        self.tc=label(head,'',15,MINT,False,True);self.tc.pack(side='right')
        self.stage=label(center,'',12,SOFT);self.stage.pack(fill='x',padx=13,pady=(0,9))
        self.canvas=tk.Canvas(center,width=100,height=112,highlightthickness=0,bg='#050606',bd=0)
        self.canvas.pack(fill='both',expand=True,padx=1)
        self.canvas.bind('<Configure>',lambda e:self.paint())
        status=region(center);status.pack(fill='x',padx=14,pady=(9,5))
        self.mode_text=label(status,'',12,MINT);self.mode_text.pack(side='left')
        self.count=label(status,'',13,SOFT,False,True);self.count.pack(side='right')
        seek=region(center);seek.pack(fill='x',padx=11,pady=(3,9))
        button(seek,'−1',lambda:self.move(-1)).pack(side='left')
        button(seek,'+1',lambda:self.move(1)).pack(side='right')
        self.bar=tk.Scale(seek,variable=self.scrub,from_=1,to=96,command=self.seek,showvalue=False,orient='horizontal',
            troughcolor=BG,highlightthickness=0,sliderrelief='flat',bg=MINT,activebackground='#c5ffe4',bd=0,sliderlength=14,width=11)
        self.bar.pack(fill='x',expand=True,side='left',padx=10)
        self.tools=region(center);self.tools.pack(fill='x',padx=11,pady=(0,9))
        self.bcompare=button(self.tools,'原设置',lambda:self.set_mode('base'));self.bcompare.pack(side='left',padx=(0,5))
        self.bcurrent=button(self.tools,'当前调整',lambda:self.set_mode('adjust'));self.bcurrent.pack(side='left')
        self.bmodel=button(self.tools,'模型图',self.model);self.bmodel.pack(side='left',padx=5)
        self.bstill=button(self.tools,'存 4K 静帧',self.print_frame);self.bstill.pack(side='right')
        self.note=label(center,'',12,SOFT,justify='left',wraplength=522)
        self.note.pack(fill='x',padx=14,pady=(2,9))
        center.bind('<Configure>',lambda e:self.note.configure(wraplength=max(357,e.width-28)))
        bottom=region(center,BG);bottom.pack(fill='x',padx=9,pady=(0,10))
        self.bopen=button(bottom,'打开三维工程',self.open_scene);self.bopen.pack(side='left')
        self.bobjects=button(bottom,'三维物体',self.objects);self.bobjects.pack(side='left',padx=(5,0))
        button(bottom,'重渲与导出',self.tasks,True).pack(side='left',padx=(5,0))
        button(bottom,'输出目录',lambda:self.open_folder(ART/'delivery')).pack(side='right')
        button(bottom,'配置目录',lambda:self.open_folder(ART/'comps')).pack(side='right',padx=5)
        right=region(main);right.grid(row=0,column=2,sticky='nsew')
        label(right,'02   /   合成图层',13,SOFT,True).pack(fill='x',padx=13,pady=(13,8))
        field(right,self.query).pack(fill='x',padx=11,ipady=5)
        self.query.trace_add('write',lambda *_:self.filter_layers())
        a,self.layers=choices(right,3);a.pack(expand=True,fill='both',padx=10,pady=7)
        self.layers.bind('<<ListboxSelect>>',self.pick_layer)
        self.key_label=label(right,'',12,MINT);self.key_label.pack(fill='x',padx=12,pady=(2,6))
        self.pick=combo(right,[]);self.pick.pack(fill='x',padx=12)
        self.pick.bind('<<ComboboxSelected>>',lambda e:self.prop_changed())
        row=region(right);row.pack(fill='x',padx=12,pady=7)
        self.op=combo(row,['替换','增加','乘以']);self.op.pack(fill='x',expand=True,side='left',padx=(0,3))
        self.interp=combo(row,['固定值','线性关键帧','保持关键帧']);self.interp.pack(fill='x',expand=True,side='left',padx=(3,0))
        self.op.bind('<<ComboboxSelected>>',lambda e:self.op_changed())
        self.base_value=label(right,'',12,DIM);self.base_value.pack(fill='x',padx=13,pady=(0,5))
        r=region(right);r.pack(fill='x',padx=12,pady=(0,6))
        button(r,'应用',self.apply,True).pack(side='right',padx=(5,0))
        self.input=field(r,self.value);self.input.pack(fill='x',expand=True,side='left',ipady=5)
        self.input.bind('<Return>',lambda e:self.apply())
        self.hint=label(right,'',12,SOFT,justify='left',wraplength=273,height=2);self.hint.pack(fill='x',padx=12,pady=(0,4))
        actions=region(right);actions.pack(fill='x',padx=12,pady=(0,12))
        button(actions,'删此帧',lambda:self.remove('key')).pack(side='left')
        button(actions,'重置参数',lambda:self.remove('param')).pack(side='left',padx=5)
        button(actions,'重置图层',lambda:self.remove('all')).pack(side='right')
        self.confirm=region(root,WELL)
        root.protocol('WM_DELETE_WINDOW',self.cancel)
        root.bind('<Control-s>',lambda e:self.save())
        root.bind('<Control-z>',lambda e:self.undo())
        root.bind('<Control-Left>',lambda e:self.move(-1))
        root.bind('<Control-Right>',lambda e:self.move(1))
        root.report_callback_exception=self.exception
        self.filter_shots();self.open('00')
    def exception(self,cls,e,tb):
        try:self.tell('检查设置  /  '+str(e),True)
        except Exception:pass
        if self.testing:traceback.print_exception(cls,e,tb)
    def tell(self,t,error=False):
        self.foot.configure(text=str(t).splitlines()[0][:118],fg=ALERT if error else SOFT)
    def dirty(self):
        self.dot.configure(text='有未保存的更改' if self.store.dirty else '已保存',fg=MINT if self.store.dirty else SOFT)
    def filter_shots(self):
        text=self.search.get().strip().lower();self.shotlist=[]
        self.shots.delete(0,'end')
        for n,(_,_,name) in CUT.items():
            if text not in (n+' '+name).lower():continue
            self.shotlist.append(n)
            self.shots.insert('end','  '+n+'    '+(name if n!='00' else '四秒声明'))
        if self.n in self.shotlist:select(self.shots,self.shotlist.index(self.n))
    def pick_shot(self,e=None):
        v=self.shots.curselection()
        if v and self.n!=self.shotlist[v[0]]:self.open(self.shotlist[v[0]])
    def open(self,n):
        self.n=n;self.obj='';self.prop='';self.lo,self.hi,self.name=CUT[n]
        self.query.set('')
        if n in self.shotlist:select(self.shots,self.shotlist.index(n))
        self.title.config(text=n+'   '+('片头声明' if n=='00' else self.name))
        self.updating=True;self.bar.config(to=self.hi-self.lo+1)
        self.bar.set(proofs.shot_frame(n,proofs.hero(n))-self.lo+1)
        self.updating=False
        self.bopen.config(text='打开三维工程' if int(n)<49 else '字卡配置目录')
        self.bobjects.config(state='normal' if int(n)<49 else 'disabled')
        self.bmodel.config(state='normal' if int(n)<49 else 'disabled')
        self.view_mode='adjust'
        self.jump(self.lo+self.scrub.get()-1,True)
        if int(n)==0:self.note.config(text='选单字后可打开对应的三维字模。选总控或灯阵可打开灯罩、连杆与相机。')
        elif int(n)>=49:self.note.config(text='标识原稿存放在 assets / credits。字卡的逐层位置与透明度曲线见 comps / credits.json。' if n!='52' else '最后 19 帧为片尾留黑。这里不叠加图层。')
        elif n in ('07','08','09','21','39','40','41','42','45'):
            self.note.config(text='蒸汽亮度和密度可以在合成图层中调整。移动喷口后，需要在 Blender 中保存，再更新投影并重算流体。')
        elif int(n)>=46:self.note.config(text='主标题字形由程序绘制。选中单个字母可调偏移、拉伸、旋转与延迟。模型图只显示机械底层。')
        else:self.note.config(text='模型图固定在代表帧。合成预览读取现有光照和深度缓存。修改三维物体、灯光或相机后，请先更新对应镜头缓存。')
        self.tell('先选图层和参数，输入数值后点击应用。按 Ctrl S 写入配置。Ctrl 加左右方向键逐帧查看。')
    def jump(self,k,force=False):
        if k==self.k and not force:return
        self.k=k;self.meta=cue.baseline(self.n,k);self.objs=units(self.meta);self.f=self.meta['frame']
        self.tc.configure(text=when(k))
        self.stage.config(text=('本镜第 %d / %d 帧     ·     剪辑帧 %04d     ·     '%(k-self.lo+1,self.hi-self.lo+1,k))+
                          ('片头帧 %02d'%self.f if self.n=='00' else '正片帧 %04d'%self.f))
        self.count.config(text='%04d    /    2031'%(k+1))
        self.filter_layers()
        if self.view_mode=='model':self.view_mode='adjust'
        self.refresh()
    def seek(self,v):
        if self.updating or self.n is None:return
        k=self.lo+int(float(v))-1
        if self.lo<=k<=self.hi:self.jump(k)
    def move(self,inc):
        k=min(self.hi,max(self.lo,self.k+inc))
        self.bar.set(k-self.lo+1);self.jump(k)
    def filter_layers(self):
        if not self.n or not hasattr(self,'layers') or not self.meta:return
        word=self.query.get().lower().strip()
        self.layers.delete(0,'end');self.pool_names=[]
        for obj,info in self.objs.items():
            kind=info.get('fx_type','')
            title=KINDS.get(kind,kind)+'    /    '+obj if obj else '镜头总控'
            if word and word not in (title+' '+kind).lower() and obj:continue
            if not params(info):continue
            self.pool_names.append(obj);tag='● ' if target(self.store.active,self.n,obj) else '   '
            self.layers.insert('end',tag+title)
        if not self.pool_names:
            self.pick.configure(values=[]);self.pick.set('');self.value.set('');self.prop=None;self.properties=[]
            self.base_value.config(text='');self.key_label.config(text='此镜无可调合成图层')
            self.hint.config(text='');return
        index=self.pool_names.index(self.obj) if self.obj in self.pool_names else 0
        select(self.layers,index);self.pick_layer()
    def pick_layer(self,e=None):
        idx=self.layers.curselection()
        if not idx:return
        self.obj=self.pool_names[idx[0]]
        data=self.objs[self.obj];self.properties=params(data)
        if self.n=='00':self.bopen.config(text='打开单字模型' if data.get('fx_type')=='type' else '打开灯架模型')
        self.key_label.config(text=(self.obj or '镜头总控')[:34])
        self.pick.config(values=[LABELS.get(key,key)+'    /    '+key if key in LABELS else key for key in self.properties])
        self.pick.current(self.properties.index(self.prop) if self.prop in self.properties else 0)
        self.prop_changed()
    def prop_changed(self):
        if self.pick.current()<0 or not self.properties:return
        self.prop=self.properties[self.pick.current()]
        v=self.objs[self.obj][self.prop]
        op,value=param_state(self.store.active,self.n,self.obj,self.prop)
        self.op.current(['','+','*'].index(op))
        self.interp.current((2 if value.get('hold') else 1) if isinstance(value,dict) else 0)
        change=desk.keyed(value,self.f) if value is not None else v
        self.value.set(decimal(change))
        self.base_value.config(text='本帧原值    '+decimal(v)[:30])
        if isinstance(value,dict):
            times=[int(t) for t,x in value['keys']]
            loc=[f if self.n=='00' else f+LEAD-self.lo+1 for f in times]
            self.hint.config(text=('◆ 此帧有关键帧   ' if self.f in times else '')+'镜内关键帧  '+', '.join(map(str,loc))[:54])
        elif type(v) is bool:self.hint.config(text='1 为显示或开启，0 为隐藏或关闭。')
        elif self.prop=='ink' and self.obj:self.hint.config(text='色号 0 为白、1 为红、2 为绿。')
        elif self.prop in ('u','v','bu','bv'):self.hint.config(text='画幅左上角为 0，右下角为 1。可用增加模式保留原动画。')
        elif type(v) is str:self.hint.config(text='文字支持固定值或保持关键帧。署名使用工程内的西文字体。')
        else:self.hint.config(text='固定值作用于整镜。需要变化时，在不同帧输入数值并分别应用关键帧。')
    def op_changed(self):
        if self.prop:self.value.set([decimal(self.objs[self.obj][self.prop]),'0','1'][self.op.current()])
    def apply(self):
        if not self.prop:return
        try:
            self.store.change(self.n,self.obj,self.prop,self.objs[self.obj][self.prop],self.value.get(),self.f,
               ['','+','*'][self.op.current()],['fixed','linear','step'][self.interp.current()])
        except (ValueError,OverflowError) as e:self.tell('未应用    '+str(e),True);return
        self.changed('已应用到工作预览。确认后按 Ctrl S 保存。')
    def remove(self,mode):
        if not self.prop:return
        if mode=='all':self.store.rollback_object(self.n,self.obj)
        elif mode=='key':
            if not isinstance(param_state(self.store.active,self.n,self.obj,self.prop)[1],dict):
                self.tell('这个参数没有设置关键帧。');return
            self.store.clear(self.n,self.obj,self.prop,self.f)
        else:self.store.clear(self.n,self.obj,self.prop)
        self.changed('已恢复图层或参数。点击撤销可返回上一步。')
    def changed(self,text):
        self.filter_layers();self.dirty();self.view_mode='adjust';self.refresh();self.tell(text)
    def save(self):
        try:self.store.save()
        except Exception as e:self.tell(str(e),True);return False
        self.dirty();self.tell('设置已保存到 comps / overrides.json。原始工程和已导出的影片保持不变。')
        return True
    def undo(self):
        if self.store.undo:self.store.rewind();self.changed('已撤销上一步调整。')
    def reload(self):
        if self.store.dirty:
            self.ask('重载将放弃尚未保存的更改。','重载',self.do_reload);return
        self.do_reload()
    def do_reload(self):
        self.store.reload()
        cards.load_sheet.cache_clear();cards.ink.cache_clear()
        import impression
        impression.expose.cache_clear();impression.info.cache_clear()
        self.jump(self.k,True);self.dirty();self.tell('已重新载入设置。')
    def set_mode(self,flag):
        self.view_mode=flag;self.refresh()
    def display(self,img,caption):
        self.image=img;self.mode_text.config(text=caption);self.paint()
    def paint(self):
        if self.image is None:return
        w=self.canvas.winfo_width();h=self.canvas.winfo_height()
        if min(w,h)<4:return
        size=self.image.size;ratio=min(w/size[0],h/size[1])
        rw=max(1,round(size[0]*ratio));rh=max(1,round(size[1]*ratio))
        self.photo=ImageTk.PhotoImage(self.image.resize((rw,rh),Image.Resampling.LANCZOS))
        self.canvas.delete('all');self.canvas.create_image(w//2,h//2,anchor='center',image=self.photo)
    def get_card(self,path,caption):
        if not path.is_file():return False
        with Image.open(path) as im:self.display(im.convert('RGB'),caption)
        return True
    def model(self):
        if int(self.n)>=49:return
        self.view_mode='model'
        k=proofs.shot_frame(self.n,proofs.hero(self.n))
        self.bar.set(k-self.lo+1)
        if k!=self.k:self.jump(k)
        self.view_mode='model'
        self.refresh()
    def refresh(self):
        self.preview_ticket+=1
        if self.delayed is not None:
            try:self.root.after_cancel(self.delayed)
            except tk.TclError:pass
            self.delayed=None
        for b,mode in [(self.bmodel,'model'),(self.bcompare,'base'),(self.bcurrent,'adjust')]:
            b.configure(fg=MINT if self.view_mode==mode else INK,bg='#234439' if self.view_mode==mode else WELL)
        name=proofs.file(self.n)
        if self.view_mode=='model':
            if not self.get_card(proofs.REVIEW/'model'/name,'三维模型     /     导出时的代表帧'):self.tell('找不到模型对照图。',True)
            return
        if self.testing:return
        if int(self.n)<49:
            if self.n=='00':
                have=(ART/'opening/renders'/('Bell_%04d.exr'%(self.k+1))).exists() and (ART/'opening/renders/relief'/('Die_%04d.exr'%(self.k+1))).exists()
                pic=proofs.REVIEW/'intro'/('%02d.jpg'%self.k)
            else:
                have=(ART/'renders'/self.n/('F%04d.exr'%(self.k-LEAD))).exists()
                pic=proofs.REVIEW/proofs.file(self.n,min(proofs.points(self.n),key=lambda t:abs(t-(self.k-LEAD))))
            if not have:
                self.get_card(pic,'邻近样帧  /  重渲当前帧后可实时合成')
                self.tell('未渲染当前帧。参数可编辑，可在渲染工具中生成当前帧。')
                return
        if self.n=='00':
            self.get_card(proofs.REVIEW/'intro'/('%02d.jpg'%self.k),'交付快照     /     正在计算预览')
        elif self.k==proofs.shot_frame(self.n,proofs.hero(self.n)):
            self.get_card(proofs.REVIEW/name,'交付快照     /     正在计算预览')
        else:
            self.image=None;self.canvas.delete('all');self.mode_text.configure(text='正在计算预览…')
        ticket=self.preview_ticket;self.delayed=self.root.after(165,lambda:self.schedule(ticket))
    def schedule(self,ticket):
        self.delayed=None
        if ticket!=self.preview_ticket or self.closing:return
        if self.job and not self.job.done():
            self.delayed=self.root.after(70,lambda:self.schedule(ticket));return
        cfg={} if self.view_mode=='base' else copy.deepcopy(self.store.active)
        self.job=self.pool.submit(frame_image,self.k,cfg)
        self.root.after(70,lambda:self.collect(ticket,self.job))
    def collect(self,ticket,job):
        if self.closing or ticket!=self.preview_ticket:return
        if not job.done():
            self.root.after(70,lambda:self.collect(ticket,job));return
        try:
            img=job.result()
            self.display(img,('当前调整' if self.view_mode=='adjust' else '原设置')+'     /     工作预览')
        except Exception as exc:
            self.mode_text.configure(text='预览未完成')
            self.tell(str(exc),True)
    def print_frame(self):
        if self.writing and not self.writing.done():return
        self.bstill.configure(state='disabled');self.tell('正在按当前参数计算 3840 × 2160 的 16 位 PNG…')
        self.writing=self.pool.submit(save_view,self.k,copy.deepcopy(self.store.active))
        self.root.after(120,self.poll_write)
    def poll_write(self):
        if self.closing:return
        if not self.writing.done():self.root.after(130,self.poll_write);return
        try:self.tell('已写入输出目录   /   '+self.writing.result().name)
        except Exception as exc:self.tell(str(exc),True)
        finally:self.bstill.configure(state='normal')
    def objects(self):
        import objects
        objects.dialog(self)
    def tasks(self):
        import renderbox
        renderbox.dialog(self)
    def open_folder(self,path):
        path.mkdir(exist_ok=True,parents=True)
        if os.name=='nt':os.startfile(str(path))
        else:self.tell(path)
    def open_scene(self):
        if int(self.n)>=49:return self.open_folder(ART/'comps')
        try:
            path=scene_file(self.n)
            if self.n=='00' and self.objs.get(self.obj,{}).get('fx_type')=='type':path=ART/'opening/02_Letterpress.blend'
            subprocess.Popen([BL,'-noaudio',str(path),'-P',str(STUDIO/'locate.py'),'--',str(self.k-self.lo+1),self.obj])
        except OSError as e:self.tell('无法打开 Blender    '+str(e),True)
    def ask(self,msg,confirm,fn,third=False):
        for w in self.confirm.winfo_children():w.destroy()
        self.confirm.place(relx=.5,rely=.51,anchor='center')
        label(self.confirm,msg,15,INK,True).pack(padx=23,pady=19)
        row=region(self.confirm,WELL);row.pack(padx=17,pady=(0,15))
        def do(f):
            self.confirm.place_forget()
            if f:f()
        button(row,'取消',lambda:do(None)).pack(side='left',padx=4)
        if third:button(row,'放弃更改',lambda:do(self.close)).pack(side='left',padx=4)
        button(row,confirm,lambda:do(fn),True).pack(side='left',padx=4)
        self.confirm.lift()
    def close(self):
        self.closing=True
        if self.delayed is not None:self.root.after_cancel(self.delayed)
        self.pool.shutdown(wait=False,cancel_futures=False);self.root.destroy()
    def cancel(self):
        if getattr(self,'jobs',None) and self.jobs.winfo_exists():
            self.jobs.lift();return
        if self.store.dirty:
            self.ask('调整还没有保存，要保存后退出吗？','保存并退出',lambda:self.save() and self.close(),True)
        else:self.close()
def run():
    root=tk.Tk();app=Inspector(root);root.mainloop()
if __name__=='__main__':run()

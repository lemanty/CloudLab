"""界面层：选来源 → 后台读取 → 在主线程更新表格。"""
import tkinter as tk
from tkinter import ttk
from queue import Queue, Empty
from threading import Thread
from datetime import datetime
import devices

SOURCES = {
    "演示数据": (devices.demo, "模拟 3 台云手机，未连接云账号。修改 devices.py 的 demo() 可改变这些数据。"),
    "本机安卓": (devices.local, "AVD 是保存的配置，ADB 是当前连接。同一台手机可能有两条记录。"),
    "华为云 CPH": (devices.cloud, "仅查询指定区域的云手机列表。选择后点「读取列表」才会请求云端。")
}


class Panel:
    def __init__(self, root):
        self.root = root
        self.results = Queue()
        root.title("AndroidLab  /  设备观察台")
        root.geometry("940x530")
        root.minsize(760,460)
        root.configure(bg="#f2f5fa")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=38, font=("Microsoft YaHei UI",10),
                        foreground="#193450", background="white", borderwidth=0)
        style.configure("Treeview.Heading", padding=9, background="#dfe9f4",
                        font=("Microsoft YaHei UI",10,"bold"), relief="flat")
        head = tk.Frame(root,bg="#122b45",padx=26,pady=17)
        head.pack(fill="x")
        tk.Label(head,text="AndroidLab    /    设备观察台",font=("Microsoft YaHei UI",16,"bold"),
                 fg="white",bg="#122b45").pack(side="left")
        tk.Label(head,text="只读模式",fg="#76e4cf",bg="#122b45",font=("Microsoft YaHei UI",11)).pack(side="right")
        bar = tk.Frame(root,bg="#f2f5fa")
        bar.pack(fill="x",padx=26,pady=(21,10))
        self.source = ttk.Combobox(bar,state="readonly",values=list(SOURCES),
                                   font=("Microsoft YaHei UI",11),width=18)
        self.source.current(0)
        self.source.pack(side="left",ipady=5)
        self.source.bind("<<ComboboxSelected>>",self.reset)
        self.button = tk.Button(bar,text="读取列表",command=self.load,bg="#006d64",
                         fg="white",relief="flat",padx=20,pady=7,font=("Microsoft YaHei UI",10))
        self.button.pack(side="right")
        self.note = tk.Label(root,bg="#f2f5fa",fg="#405775",font=("Microsoft YaHei UI",10))
        self.note.pack(anchor="w",padx=26,pady=(0,15))
        area = tk.Frame(root)
        area.pack(fill="both",expand=True,padx=26)
        self.grid = ttk.Treeview(area,columns=("name","state","region","key"),show="headings")
        for key,title,w in zip(self.grid["columns"],["名称","状态","区域 / 来源","标识"],[205,116,145,360]):
            self.grid.heading(key,text=title,anchor="w")
            self.grid.column(key,width=w,minwidth=70)
        scroll=ttk.Scrollbar(area,command=self.grid.yview)
        scroll.pack(side="right",fill="y")
        self.grid.configure(yscrollcommand=scroll.set)
        self.grid.pack(fill="both",expand=True)
        self.grid.tag_configure("even",background="#f5f9fc")
        self.status=tk.Label(root,bg="#f2f5fa",font=("Microsoft YaHei UI",10),wraplength=720)
        self.status.pack(anchor="w",padx=26,pady=16)
        self.load()

    def reset(self,event=None):
        self.grid.delete(*self.grid.get_children())
        self.note.config(text=SOURCES[self.source.get()][1])
        self.status.config(text="等待读取",fg="#405775")

    def load(self):
        self.reset()
        source=self.source.get()
        self.button.config(state="disabled")
        self.source.config(state="disabled")
        self.status.config(text="读取中…")
        def work():
            try:
                self.results.put((SOURCES[source][0](),None))
            except Exception as e:
                # 不打印云端响应或密钥
                msg = str(e) if type(e) is ValueError and str(e).startswith(("未配置","区域代码","超过本示例")) else (
                    f"读取失败 · {type(e).__name__} {getattr(e,'status_code','')}  请检查 SDK、区域、网络和只读权限。")
                self.results.put(([],msg))
        Thread(target=work,daemon=True).start()
        self.poll()

    def poll(self):
        try:
            rows,error=self.results.get_nowait()
        except Empty:
            self.root.after(80,self.poll)
            return
        for i,d in enumerate(rows):
            self.grid.insert("","end",values=(d.name,d.state,d.region,d.key),tags=("even" if i%2 else "odd",))
        self.status.config(text=error or f"{self.source.get()}    ·    {len(rows)} 条记录    ·    {datetime.now():%H:%M:%S}",
                           fg="#a23625" if error else "#006d64")
        self.button.config(state="normal")
        self.source.config(state="readonly")


if __name__ == "__main__":
    root=tk.Tk()
    Panel(root)
    root.mainloop()

import tkinter as tk
from tkinter import messagebox
from datetime import datetime

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("My Daily To-Do")
        self.root.geometry("550x700")
        self.root.configure(bg="#f0f2f5")

        # === 標題列 ===
        title = tk.Label(root, text="My Daily To-Do", bg="#4a6bff", fg="white",
                         font=("Arial", 20), pady=15)
        title.pack(fill=tk.X)

        # === 輸入區 ===
        input_frame = tk.Frame(root, bg="#f0f2f5", pady=10)
        input_frame.pack(fill=tk.X)

        self.task_entry = tk.Entry(input_frame, font=("Arial", 16))
        self.task_entry.pack(side=tk.LEFT, padx=(20, 10), fill=tk.X, expand=True)
        self.task_entry.insert(0, "Task...")

        self.time_entry = tk.Entry(input_frame, font=("Arial", 16), width=12)
        self.time_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.time_entry.insert(0, "HH:MM")  # 提示使用者輸入時間

        add_btn = tk.Button(input_frame, text="+ Add Task", bg="#4caf50", fg="white",
                            font=("Arial", 14), command=self.add_task)
        add_btn.pack(side=tk.LEFT, padx=(10,20))

        # === 任務列表 ===
        self.task_frame = tk.Frame(root, bg="#f0f2f5")
        self.task_frame.pack(fill=tk.BOTH, expand=True, padx=20)

        self.tasks = []  # 儲存任務: (task_text, time_str, checkbox_var, label_widget)

        # === 按鈕區 ===
        btn_frame = tk.Frame(root, bg="#f0f2f5", pady=10)
        btn_frame.pack(fill=tk.X)

        complete_btn = tk.Button(btn_frame, text="Complete", bg="#2196f3", fg="white",
                                 font=("Arial", 14), command=self.mark_complete)
        complete_btn.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)

        delete_btn = tk.Button(btn_frame, text="Delete", bg="#f44336", fg="white",
                               font=("Arial", 14), command=self.delete_tasks)
        delete_btn.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)

        sort_btn = tk.Button(btn_frame, text="Sort by Time", bg="#ff9800", fg="white",
                             font=("Arial", 14), command=self.sort_by_time)
        sort_btn.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)

        # === 統計 ===
        self.stats_label = tk.Label(root, text="Total: 0  Completed: 0  Incomplete: 0",
                                    bg="#f8f9fa", fg="#555", font=("Arial", 15), pady=15)
        self.stats_label.pack(fill=tk.X)

    def add_task(self):
        text = self.task_entry.get().strip()
        time_str = self.time_entry.get().strip()
        if not text:
            return
        var = tk.IntVar()
        cb = tk.Checkbutton(self.task_frame, variable=var, bg="#f0f2f5")
        lbl = tk.Label(self.task_frame, text=f"{text}  [{time_str}]", font=("Arial", 16), anchor="w", bg="#f0f2f5")
        row = len(self.tasks)

        cb.grid(row=row, column=0, padx=5, pady=5)
        lbl.grid(row=row, column=1, sticky="w", padx=5, pady=5)

        self.tasks.append((text, time_str, var, lbl))
        self.task_entry.delete(0, tk.END)
        self.time_entry.delete(0, tk.END)
        self.update_stats()

    def mark_complete(self):
        for text, time_str, var, lbl in self.tasks:
            if var.get():
                lbl.config(fg="gray", font=("Arial", 16, "overstrike"))
        self.update_stats()

    def delete_tasks(self):
        new_tasks = []
        for i, (text, time_str, var, lbl) in enumerate(self.tasks):
            if var.get():
                lbl.grid_forget()
                self.task_frame.grid_slaves(row=i, column=0)[0].grid_forget()
            else:
                new_tasks.append((text, time_str, var, lbl))
        self.tasks = new_tasks
        self.reorder_tasks()
        self.update_stats()

    def reorder_tasks(self):
        for i, (text, time_str, var, lbl) in enumerate(self.tasks):
            cb = tk.Checkbutton(self.task_frame, variable=var, bg="#f0f2f5")
            cb.grid(row=i, column=0, padx=5, pady=5)
            lbl.grid(row=i, column=1, sticky="w", padx=5, pady=5)

    def update_stats(self):
        total = len(self.tasks)
        completed = sum(1 for text, time_str, var, lbl in self.tasks if lbl.cget("fg") == "gray")
        incomplete = total - completed
        self.stats_label.config(text=f"Total: {total}  Completed: {completed}  Incomplete: {incomplete}")

    def sort_by_time(self):
        def parse_time(t):
            try:
                return datetime.strptime(t, "%H:%M")
            except:
                return datetime.max  # 沒輸入或格式錯誤的排最後

        self.tasks.sort(key=lambda x: parse_time(x[1]))
        self.reorder_tasks()


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()

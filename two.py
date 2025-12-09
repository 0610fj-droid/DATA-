import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import json
import os

FILE_NAME = "tasks.json"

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
        self.time_entry.insert(0, "HH:MM")

        add_btn = tk.Button(input_frame, text="+ Add Task", bg="#4caf50", fg="white",
                            font=("Arial", 14), command=self.add_task)
        add_btn.pack(side=tk.LEFT, padx=(10,20))

        # === 任務列表 ===
        self.task_frame = tk.Frame(root, bg="#f0f2f5")
        self.task_frame.pack(fill=tk.BOTH, expand=True, padx=20)

        # 統一使用 6 個元素的格式：(text, time_str, completed, var, lbl, cb_or_done)
        self.tasks = []

        # === 按鈕區 ===
        btn_frame = tk.Frame(root, bg="#f0f2f5", pady=10)
        btn_frame.pack(fill=tk.X)

        tk.Button(btn_frame, text="Complete", bg="#2196f3", fg="white",
                  font=("Arial", 14), command=self.mark_complete).pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        tk.Button(btn_frame, text="Delete", bg="#f44336", fg="white",
                  font=("Arial", 14), command=self.delete_tasks).pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        tk.Button(btn_frame, text="Sort by Time", bg="#ff9800", fg="white",
                  font=("Arial", 14), command=self.sort_by_time).pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)

        # === 統計 ===
        self.stats_label = tk.Label(root, text="Total: 0  Completed: 0  Incomplete: 0",
                                    bg="#f8f9fa", fg="#555", font=("Arial", 15), pady=15)
        self.stats_label.pack(fill=tk.X)

        self.load_tasks()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def add_task(self):
        text = self.task_entry.get().strip()
        time_str = self.time_entry.get().strip()
        if not text or text == "Task...":
            return

        var = tk.IntVar()
        cb = tk.Checkbutton(self.task_frame, variable=var, bg="#f0f2f5")

        display_time = time_str if time_str and time_str != "HH:MM" else "No time"
        lbl = tk.Label(self.task_frame,
                       text=f"{text}  [{display_time}]",
                       font=("Arial", 16), anchor="w", justify="left",
                       wraplength=380, bg="#f0f2f5", pady=4)

        row = len(self.tasks)
        cb.grid(row=row, column=0, padx=(10,5), pady=6, sticky="w")
        lbl.grid(row=row, column=1, sticky="we", padx=(0,10), pady=6)

        # 永遠存 6 個元素！最後一個是 cb（未完成）或 Done Label（已完成）
        self.tasks.append([text, time_str, False, var, lbl, cb])

        self.task_entry.delete(0, tk.END)
        self.task_entry.insert(0, "Task...")
        self.time_entry.delete(0, tk.END)
        self.time_entry.insert(0, "HH:MM")
        self.update_stats()

    def mark_complete(self):
        for i, task in enumerate(self.tasks):
            text, time_str, completed, var, lbl, widget = task
            if var.get() == 1 and not completed:
                # 標記完成
                task[2] = True

                # 移除 checkbox
                widget.grid_forget()

                # 換成綠色 Done
                done_lbl = tk.Label(self.task_frame, text="Done", fg="#4caf50",
                                  bg="#f0f2f5", font=("Arial", 12, "bold"))
                done_lbl.grid(row=i, column=0, padx=(10,5), pady=6)

                # 文字加刪除線
                lbl.config(fg="gray", font=("Arial", 16, "overstrike"))

                # 更新最後一個元素為 Done label
                task[5] = done_lbl

        self.update_stats()

    def delete_tasks(self):
        rows_to_delete = []
        has_completed = any(task[2] for task in self.tasks)

        for i, task in enumerate(self.tasks):
            text, time_str, completed, var, lbl, widget = task
            if var.get() == 1 or (completed and has_completed and messagebox.askyesno(
                "刪除已完成任務", "是否一併刪除所有已完成的任務？", parent=self.root)):
                rows_to_delete.append(i)

        # 只有問過一次
        if has_completed and rows_to_delete and not any(self.tasks[i][2] and self.tasks[i][3].get() == 1 for i in rows_to_delete):
            if messagebox.askyesno("刪除已完成任務", "是否一併刪除所有已完成的任務？", parent=self.root):
                for i, task in enumerate(self.tasks):
                    if task[2]:
                        rows_to_delete.append(i)

        # 實際刪除
        for i in sorted(rows_to_delete, reverse=True):
            self.tasks[i][4].grid_forget()  # lbl
            self.tasks[i][5].grid_forget()  # cb or Done
            self.tasks.pop(i)

        self.reorder_tasks()
        self.update_stats()

    def reorder_tasks(self):
        for widget in self.task_frame.grid_slaves():
            widget.grid_forget()

        for i, (text, time_str, completed, var, lbl, widget) in enumerate(self.tasks):
            widget.grid(row=i, column=0, padx=(10,5), pady=6, sticky="w")
            lbl.grid(row=i, column=1, sticky="we", padx=(0,10), pady=6)
            if completed:
                lbl.config(fg="gray", font=("Arial", 16, "overstrike"))

    def sort_by_time(self):
        def parse_time(t):
            try:
                return datetime.strptime(t, "%H:%M")
            except:
                return datetime.max
        self.tasks.sort(key=lambda x: parse_time(x[1]))
        self.reorder_tasks()

    def update_stats(self):
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t[2])
        self.stats_label.config(text=f"Total: {total}  Completed: {completed}  Incomplete: {total-completed}")

    def save_tasks(self):
        data = {
            "tasks": [
                {"text": t[0], "time": t[1], "completed": t[2]}
                for t in self.tasks
            ]
        }
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")

    def load_tasks(self):
        if not os.path.exists(FILE_NAME):
            return
        try:
            with open(FILE_NAME, "r", encoding="utf-8") as f:
                raw = json.load(f)
            tasks_data = raw.get("tasks", raw if isinstance(raw, list) else [])

            for task in tasks_data:
                text = task.get("text", "")
                time_str = task.get("time", "")
                completed = task.get("completed", False)

                var = tk.IntVar(value=0)
                if completed:
                    widget = tk.Label(self.task_frame, text="Done", fg="#4caf50",
                                    bg="#f0f2f5", font=("Arial", 12, "bold"))
                else:
                    widget = tk.Checkbutton(self.task_frame, variable=var, bg="#f0f2f5")

                display_time = time_str if time_str and time_str != "HH:MM" else "No time"
                lbl = tk.Label(self.task_frame,
                               text=f"{text}  [{display_time}]",
                               font=("Arial", 16), anchor="w", justify="left",
                               wraplength=380, bg="#f0f2f5", pady=4)

                row = len(self.tasks)
                widget.grid(row=row, column=0, padx=(10,5), pady=6, sticky="w")
                lbl.grid(row=row, column=1, sticky="we", padx=(0,10), pady=6)

                if completed:
                    lbl.config(fg="gray", font=("Arial", 16, "overstrike"))

                self.tasks.append([text, time_str, completed, var, lbl, widget])
            self.update_stats()
        except Exception as e:
            print("載入失敗:", e)

    def on_close(self):
        self.save_tasks()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
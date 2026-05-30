#!/usr/bin/env python3
"""
🦜 小鹦鹉专注钟 - Parrot Focus Timer
An adorable parrot-themed pomodoro timer!
"""

import tkinter as tk
from tkinter import ttk
import time
import math
import subprocess
from datetime import datetime, timedelta

# ─── 热带配色 (Tropical Color Palette) ─────────────────────────────────
GREEN = "#7ECB76"         # 鹦鹉绿
LIGHT_GREEN = "#C5F0C0"   # 浅绿
YELLOW = "#FFEAA7"        # 阳光黄
ORANGE = "#FFB347"        # 暖橙色
RED = "#FF6B6B"           # 珊瑚红
CREAM = "#FFFDF5"         # 奶白
LAVENDER = "#E8D5F5"      # 薰衣草
MINT = "#C1F0D0"          # 薄荷
CORAL = "#FF8989"         # 浅珊瑚
DARK_TEXT = "#4A4458"      # 深紫灰
ACCENT = "#50C878"         # 翠绿
WHITE = "#FFFFFF"
LIGHT_YELLOW = "#FFF8E1"  # 柔黄

# ─── 鹦鹉表情 (Parrot Emoji Faces) ─────────────────────────────────────
FACES = {
    "idle":      "(◕ᴗ◕✿)ﾉ",     # 等待
    "working":   "(๑•̀ㅂ•́)و✧",   # 专注
    "break":     "(◡ ω ◡) ~ ♪",  # 休息
    "done":      "(ﾉ◕ヮ◕)ﾉ*:･ﾟ✧", # 完成
    "pause":     "(｡•́︿•̀｡)",      # 暂停
}

class ParrotFocus:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("🦜 小鹦鹉专注钟")
        self.window.configure(bg=CREAM)
        self.window.resizable(False, False)

        # ─── 状态变量 ────────────────────────────────────────────
        self.work_duration = 25 * 60
        self.break_duration = 5 * 60
        self.current_time = self.work_duration
        self.is_working = True
        self.is_running = False
        self.sessions_completed = 0
        self.after_id = None

        # ─── 构建界面 ────────────────────────────────────────────
        self.build_ui()
        self.update_display()
        self.update_clock()

        # ─── 窗口居中 ────────────────────────────────────────────
        win_w, win_h = 420, 680
        screen_w = self.window.winfo_screenwidth()
        screen_h = self.window.winfo_screenheight()
        x = (screen_w - win_w) // 2
        y = (screen_h - win_h) // 2
        self.window.geometry(f"{win_w}x{win_h}+{x}+{y}")
        self.window.lift()
        self.window.focus_force()

    # ── 构建界面 ──────────────────────────────────────────────────
    def build_ui(self):
        # 顶部装饰
        top_bar = tk.Frame(self.window, bg=GREEN, height=6)
        top_bar.pack(fill="x")

        # 标题
        tk.Label(
            self.window, text="🦜 小鹦鹉专注钟 🦜",
            font=("Helvetica", 22, "bold"),
            fg=ACCENT, bg=CREAM
        ).pack(pady=(18, 2))

        # ─── 当前时间 ────────────────────────────────────────────
        self.clock_frame = tk.Frame(self.window, bg=CREAM)
        self.clock_frame.pack(pady=(0, 3))

        self.clock_label = tk.Label(
            self.clock_frame, text="",
            font=("Helvetica", 13), fg=DARK_TEXT, bg=CREAM
        )
        self.clock_label.pack()

        self.eta_label = tk.Label(
            self.clock_frame, text="",
            font=("Helvetica", 11), fg=CORAL, bg=CREAM
        )
        self.eta_label.pack()

        # ─── 鹦鹉角色 ────────────────────────────────────────────
        self.face_frame = tk.Frame(self.window, bg=CREAM)
        self.face_frame.pack(pady=5)

        self.canvas = tk.Canvas(
            self.face_frame, width=170, height=170,
            bg=CREAM, highlightthickness=0
        )
        self.canvas.pack()
        self._draw_parrot()

        # 表情文字
        self.face_label = tk.Label(
            self.face_frame, text=FACES["idle"],
            font=("Helvetica", 13), fg=DARK_TEXT, bg=CREAM
        )
        self.face_label.pack(pady=(6, 0))

        # ─── 倒计时 ──────────────────────────────────────────────
        self.timer_frame = tk.Frame(self.window, bg=CREAM)
        self.timer_frame.pack(pady=8)

        timer_bg = tk.Frame(self.timer_frame, bg=LIGHT_GREEN, padx=4, pady=4)
        timer_bg.pack()

        self.timer_label = tk.Label(
            timer_bg, text="25:00",
            font=("Helvetica", 52, "bold"),
            fg="#3AA05A", bg=WHITE,
            width=6, padx=22, pady=10
        )
        self.timer_label.pack()

        tk.Label(
            self.timer_frame, text="⏱ 剩余时间",
            font=("Helvetica", 10), fg=ACCENT, bg=CREAM
        ).pack(pady=(2, 0))

        # ─── 进度条 (Canvas 绘制) ──────────────────────────────────
        self.pb_frame = tk.Frame(self.window, bg=CREAM)
        self.pb_frame.pack(pady=6)
        self.pb_canvas = tk.Canvas(
            self.pb_frame, width=290, height=12,
            bg=LIGHT_GREEN, highlightthickness=0
        )
        self.pb_canvas.pack()
        self.pb_bar = self.pb_canvas.create_rectangle(
            0, 0, 0, 12, fill=ACCENT, outline=""
        )

        # ─── 模式指示 ──────────────────────────────────────────────
        self.mode_label = tk.Label(
            self.window, text="🦜 工作时间 ~ 25分钟",
            font=("Helvetica", 13), fg=DARK_TEXT, bg=CREAM
        )
        self.mode_label.pack(pady=(4, 2))

        # ─── 完成计数 ──────────────────────────────────────────────
        self.count_label = tk.Label(
            self.window, text="☆ 已完成: 0 个 ☆",
            font=("Helvetica", 12), fg=ORANGE, bg=CREAM
        )
        self.count_label.pack()

        self.parrot_icons = tk.Label(
            self.window, text="", font=("Helvetica", 16), bg=CREAM
        )
        self.parrot_icons.pack(pady=(2, 0))

        # ─── 按钮 ──────────────────────────────────────────────────
        btn_frame = tk.Frame(self.window, bg=CREAM)
        btn_frame.pack(pady=10)

        self.start_btn = tk.Button(
            btn_frame, text="✨ 开始 ✨",
            font=("Helvetica", 14, "bold"),
            bg=MINT, fg=DARK_TEXT,
            activebackground=LAVENDER,
            relief="flat", padx=20, pady=8,
            cursor="hand2", command=self.toggle_timer
        )
        self.start_btn.pack(side="left", padx=5)

        self.reset_btn = tk.Button(
            btn_frame, text="🔄 重置",
            font=("Helvetica", 12),
            bg=LIGHT_YELLOW, fg=DARK_TEXT,
            activebackground=YELLOW,
            relief="flat", padx=15, pady=8,
            cursor="hand2", command=self.reset_timer
        )
        self.reset_btn.pack(side="left", padx=5)

        # ─── 设置 ──────────────────────────────────────────────────
        settings_frame = tk.Frame(self.window, bg=CREAM)
        settings_frame.pack(pady=8)

        tk.Label(settings_frame, text="工作时间(分):",
                 font=("Helvetica", 10), bg=CREAM, fg=DARK_TEXT
        ).grid(row=0, column=0, padx=(0, 3))

        self.work_var = tk.StringVar(value="25")
        tk.Spinbox(settings_frame, from_=1, to=60,
                   textvariable=self.work_var, width=4,
                   font=("Helvetica", 11), justify="center",
                   command=self.update_settings
        ).grid(row=0, column=1, padx=(0, 15))

        tk.Label(settings_frame, text="休息时间(分):",
                 font=("Helvetica", 10), bg=CREAM, fg=DARK_TEXT
        ).grid(row=0, column=2, padx=(0, 3))

        self.break_var = tk.StringVar(value="5")
        tk.Spinbox(settings_frame, from_=1, to=30,
                   textvariable=self.break_var, width=4,
                   font=("Helvetica", 11), justify="center",
                   command=self.update_settings
        ).grid(row=0, column=3)

        # ─── 底部 ──────────────────────────────────────────────────
        bottom_bar = tk.Frame(self.window, bg=GREEN, height=6)
        bottom_bar.pack(fill="x", side="bottom")

        tk.Label(
            self.window, text="🦜 啾啾~ 专注的你最棒 🦜",
            font=("Helvetica", 9), fg=GREEN, bg=CREAM
        ).pack(side="bottom", pady=(0, 4))

    # ── 画鹦鹉 ──────────────────────────────────────────────────────
    def _draw_parrot(self):
        c = self.canvas

        # 身体 (绿色椭圆)
        c.create_oval(40, 50, 130, 150, fill=GREEN, outline="#5BA859", width=2.5)

        # 肚皮 (浅黄)
        c.create_oval(55, 75, 115, 140, fill=LIGHT_YELLOW, outline="")

        # 小翅膀
        c.create_oval(110, 60, 155, 120, fill="#5BA859", outline="#4A9048", width=2)
        c.create_arc(108, 62, 150, 118, start=20, extent=80,
                     fill=YELLOW, outline="", stipple="")

        # 头
        c.create_oval(50, 14, 115, 80, fill="#6DD474", outline="#5BA859", width=2.5)

        # 眼睛
        c.create_oval(65, 38, 80, 55, fill=WHITE, outline=DARK_TEXT, width=2)
        c.create_oval(90, 38, 105, 55, fill=WHITE, outline=DARK_TEXT, width=2)
        # 瞳孔
        c.create_oval(70, 43, 76, 51, fill=DARK_TEXT, outline="")
        c.create_oval(95, 43, 101, 51, fill=DARK_TEXT, outline="")

        # 腮红
        c.create_oval(55, 52, 68, 60, fill=CORAL, outline="", stipple="")
        c.create_oval(97, 52, 110, 60, fill=CORAL, outline="", stipple="")
        # 实际腮红用arc
        c.create_oval(55, 50, 65, 58, fill="#FFB5B5", outline="")
        c.create_oval(100, 50, 110, 58, fill="#FFB5B5", outline="")

        # 嘴巴 (橙色三角)
        c.create_polygon(75, 48, 90, 48, 82, 62, fill=ORANGE, outline="#E89230", width=1.5)

        # 小冠羽
        c.create_polygon(65, 16, 72, 2, 80, 16, fill=YELLOW, outline="", smooth=True)
        c.create_polygon(72, 18, 82, 5, 88, 18, fill=ORANGE, outline="", smooth=True)

        # 小爪子
        c.create_line(68, 148, 62, 162, fill=ORANGE, width=3, capstyle="round")
        c.create_line(68, 148, 72, 162, fill=ORANGE, width=3, capstyle="round")
        c.create_line(88, 148, 82, 162, fill=ORANGE, width=3, capstyle="round")
        c.create_line(88, 148, 92, 162, fill=ORANGE, width=3, capstyle="round")

        # 尾羽
        c.create_polygon(125, 100, 155, 130, 145, 155, 128, 135,
                         fill="#5BA859", outline="#4A9048", width=1.5, smooth=True)

        # 存储可动画的元素引用
        self.parrot_parts = {
            "wing": c.create_oval(110, 60, 155, 120, fill="#5BA859", outline="#4A9048", width=2,
                                  tags="wing"),
            "pupil_l": c.create_oval(70, 43, 76, 51, fill=DARK_TEXT, outline="", tags="pupil"),
            "pupil_r": c.create_oval(95, 43, 101, 51, fill=DARK_TEXT, outline="", tags="pupil"),
        }

    # ── 切换开始/暂停 ──────────────────────────────────────────────
    def toggle_timer(self):
        if self.is_running:
            self.pause_timer()
        else:
            self.start_timer()

    def start_timer(self):
        self.is_running = True
        self.start_btn.config(text="⏸️ 暂停", bg=YELLOW)
        self.face_label.config(text=FACES["working"] if self.is_working else FACES["break"])
        self._animate_parrot()
        self.countdown()

    def pause_timer(self):
        self.is_running = False
        self.start_btn.config(text="✨ 继续 ✨", bg=MINT)
        self.face_label.config(text=FACES["pause"])
        self.update_eta()
        if self.after_id:
            self.window.after_cancel(self.after_id)
            self.after_id = None

    # ── 倒计时 ──────────────────────────────────────────────────────
    def countdown(self):
        if not self.is_running:
            return
        if self.current_time > 0:
            self.current_time -= 1
            self.update_display()
            self.after_id = self.window.after(1000, self.countdown)
        else:
            self.timer_finished()

    def timer_finished(self):
        self.is_running = False
        self.face_label.config(text=FACES["done"])
        self.start_btn.config(text="✨ 开始 ✨", bg=MINT)

        if self.is_working:
            self.sessions_completed += 1
            self._update_parrot_icons()
            self.count_label.config(text=f"☆ 已完成: {self.sessions_completed} 个 ☆")
            self.show_notification(
                "🦜 完成啦！",
                f"太棒了！已完成 {self.sessions_completed} 个专注时段~ 休息一下吧！"
            )
        else:
            self.show_notification(
                "☕ 休息结束！",
                "准备好继续专注了吗？加油！✧"
            )
        self.blink_timer(5)

    def blink_timer(self, count):
        if count <= 0:
            self.switch_mode()
            return
        cur = self.timer_label.cget("bg")
        new_bg = YELLOW if cur == WHITE else WHITE
        self.timer_label.config(bg=new_bg)
        self.window.after(300, lambda: self.blink_timer(count - 1))

    def switch_mode(self):
        self.is_working = not self.is_working
        if self.is_working:
            self.current_time = self.work_duration
            self.mode_label.config(text=f"🦜 工作时间 ~ {self.work_duration // 60}分钟")
            self.face_label.config(text=FACES["idle"])
        else:
            self.current_time = self.break_duration
            self.mode_label.config(text=f"☕ 休息时间 ~ {self.break_duration // 60}分钟")
            self.face_label.config(text=FACES["break"])
        self.update_display()
        self.timer_label.config(bg=WHITE)

    # ── 重置 ────────────────────────────────────────────────────────
    def reset_timer(self):
        self.is_running = False
        if self.after_id:
            self.window.after_cancel(self.after_id)
            self.after_id = None
        self.current_time = self.work_duration if self.is_working else self.break_duration
        self.face_label.config(text=FACES["idle"])
        self.start_btn.config(text="✨ 开始 ✨", bg=MINT)
        self.update_display()

    # ── 更新设置 ────────────────────────────────────────────────────
    def update_settings(self):
        try:
            self.work_duration = int(self.work_var.get()) * 60
            self.break_duration = int(self.break_var.get()) * 60
            if self.is_working and not self.is_running:
                self.current_time = self.work_duration
                self.mode_label.config(text=f"🦜 工作时间 ~ {self.work_duration // 60}分钟")
            elif not self.is_running:
                self.current_time = self.break_duration
                self.mode_label.config(text=f"☕ 休息时间 ~ {self.break_duration // 60}分钟")
            self.update_display()
        except ValueError:
            pass

    # ── 更新显示 ────────────────────────────────────────────────────
    def update_display(self):
        m = self.current_time // 60
        s = self.current_time % 60
        self.timer_label.config(text=f"{m:02d}:{s:02d}")

        total = self.work_duration if self.is_working else self.break_duration
        elapsed = total - self.current_time
        pct = (elapsed / total) if total > 0 else 0
        bar_w = int(pct * 290)
        self.pb_canvas.coords(self.pb_bar, 0, 0, bar_w, 12)
        self.update_eta()

    # ── 时钟 ────────────────────────────────────────────────────────
    def update_clock(self):
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%Y年%m月%d日 %A")
        weekdays_cn = {
            "Monday": "星期一", "Tuesday": "星期二", "Wednesday": "星期三",
            "Thursday": "星期四", "Friday": "星期五", "Saturday": "星期六", "Sunday": "星期日"
        }
        for en, cn in weekdays_cn.items():
            date_str = date_str.replace(en, cn)
        self.clock_label.config(text=f"🕐 {time_str}  {date_str}")
        self.window.after(1000, self.update_clock)

    def update_eta(self):
        if self.is_running:
            eta = datetime.now() + timedelta(seconds=self.current_time)
            eta_str = eta.strftime("%H:%M")
            if self.is_working:
                self.eta_label.config(text=f"🏁 预计完成: {eta_str}")
            else:
                self.eta_label.config(text=f"☕ 休息结束: {eta_str}")
        else:
            if self.is_working and self.current_time == self.work_duration:
                self.eta_label.config(text="点击 ✨开始✨ 启动专注")
            elif not self.is_working and self.current_time == self.break_duration:
                self.eta_label.config(text="休息一下再继续吧~")
            else:
                self.eta_label.config(text="点击 ✨继续✨ 接着计时")

    # ── 鹦鹉图标 ────────────────────────────────────────────────────
    def _update_parrot_icons(self):
        icons = "🦜" * min(self.sessions_completed, 12)
        if self.sessions_completed > 12:
            icons += f" ×{self.sessions_completed}"
        self.parrot_icons.config(text=icons)

    # ── 鹦鹉动画 ────────────────────────────────────────────────────
    def _animate_parrot(self):
        if not self.is_running:
            return

        # 眨眼
        if self.current_time % 8 == 0:
            for tag in ["pupil"]:
                self.canvas.itemconfig(tag, state="hidden")
            self.window.after(120, lambda: self.canvas.itemconfig("pupil", state="normal"))

        # 翅膀微动
        offset = math.sin(time.time() * 4) * 4
        self.canvas.coords(self.parrot_parts["wing"], 110 + offset, 58, 155 + offset, 120)

        if self.is_running:
            self.window.after(1500, self._animate_parrot)

    # ── 系统通知 ────────────────────────────────────────────────────
    def show_notification(self, title, message):
        try:
            script = f'display notification "{message}" with title "{title}" sound name "Glass"'
            subprocess.run(["osascript", "-e", script], timeout=2)
        except Exception:
            pass

    # ── 运行 ────────────────────────────────────────────────────────
    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    app = ParrotFocus()
    app.run()

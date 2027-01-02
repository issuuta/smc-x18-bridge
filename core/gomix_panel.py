# -*- coding: utf-8 -*-
"""GoMix 왼쪽 패널: 연동 상태 · 장비 연동 · 큐 프로그램 · 프리젠테이션 · 활동 로그 (윈도우용·맥용이 함께 쓴다)

섹션마다 같은 규칙을 쓴다: 머리띠(이름 + 오른쪽 토글이나 버튼), 이름표 칸 LABEL, 높이 ROW의 칸과 버튼, 켜진 것은 민트색.
토글은 연동을 켜고 끄는 데만 쓰고 머리띠 오른쪽 끝에 둔다. 그 밖의 켜고 끄기는 맨 아랫줄 왼쪽의 체크박스. 오른쪽 끝은 모두 INSET에 맞춘다.
"""
import tkinter as tk
from tkinter import font as tkfont

from gomix_bridge import Desk
from gomix_windows import line_png, mac_rr, rr_png

ROW, GAP, LABEL, SIDE, EDGE = 33, 7, 100, 72, 18       # 칸 높이 · 줄 사이 · 이름표 자리 · 오른쪽 버튼 폭 · 패널 바깥 여백
INSET = 16                                            # 섹션 안에서 오른쪽 끝을 맞추는 선 (칸 · 토글 · 버튼 모두)
HEAD, PLAIN, ON, ON_LINE, OFF = "#222834", "#2a303d", "#123c39", "#1f8f83", "#2a2f3a"


def tr(ko, en):          # 앱이 켜질 때 앱의 tr로 바뀐다
    return ko


def face(ui, size, *style, mono=False):
    """패널의 글꼴. 맥은 1포인트가 1픽셀이라 같은 숫자면 글이 작게 나온다 → 칸 높이가 같은 윈도우와 비슷한 크기로 키운다"""
    return (ui.FONT_MONO if mono else ui.FONT_UI, round(size * 1.2) if ui.IS_MAC else size, *style)


class Skin(tk.Canvas):
    """둥근 칸을 매끈하게 그리는 캔버스 (패널의 모든 위젯이 이어받는다)"""
    images = {}

    def __init__(self, ui, master, height=ROW, width=None, command=None):
        kw = {"width": width} if width else {"width": 10}
        super().__init__(master, height=height, bg=master.cget("bg"), highlightthickness=0, bd=0, **kw)
        self.ui, self.C, self.command = ui, ui.C, command
        self.off = self.hover = self.press = False
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", lambda e: self.flag(hover=True))
        self.bind("<Leave>", lambda e: self.flag(hover=False, press=False))
        self.bind("<ButtonPress-1>", lambda e: self.flag(press=True))
        self.bind("<ButtonRelease-1>", self.release)
        if command:
            super().configure(cursor="hand2")

    def flag(self, **kw):
        self.__dict__.update(kw)
        self.draw()

    def release(self, e):
        self.flag(press=False)
        if not self.off and 0 <= e.x <= self.winfo_width() and 0 <= e.y <= self.winfo_height():
            self.click(e)

    def click(self, _e):
        if self.command:
            self.command()

    def draw(self):
        self.delete("all")
        if self.winfo_width() > 8:
            self.paint(self.winfo_width(), self.winfo_height())

    def paint(self, w, h):
        pass

    def box(self, x, y, w, h, r=8, fill=None, line=None):
        if self.ui.IS_MAC:
            return mac_rr(self, x, y, w, h, r, fill, line)
        key = (str(self.tk), w, h, r, fill, line)
        if key not in Skin.images:
            Skin.images[key] = tk.PhotoImage(master=self, data=rr_png(w, h, r, fill, line, 1.0))
        return self.create_image(x, y, anchor="nw", image=Skin.images[key])

    def word(self, x, y, s, room, fill=None, size=11, bold=False, anchor="w"):
        """칸에 들어가는 글: 넘치면 글자를 조금 줄이고, 그래도 넘치면 …"""
        for n in (size, size - 1, size - 2):
            f = face(self.ui, n, "bold" if bold else "normal")
            m = tkfont.Font(root=self, font=f)
            if m.measure(s) <= room:
                break
        else:
            while s and m.measure(s + "…") > room:
                s = s[:-1]
            s = s.rstrip() + "…"
        return self.create_text(x, y, text=s, font=f, fill=fill or self.C["text"], anchor=anchor)

    def tone(self, color):
        if self.off:
            return color
        return self.ui.shade(color, -.18) if self.press else self.ui.shade(color, .1) if self.hover and self.command else color


class Button(Skin):
    def __init__(self, ui, master, text, command, bg=PLAIN, fg=None, height=ROW, width=None, size=11):
        self._text, self.fill, self.ink, self.size = text, bg, fg or ui.C["text"], size
        super().__init__(ui, master, height, width, command)

    def paint(self, w, h):
        c = self.tone(OFF if self.off else self.fill)
        self.box(0, 0, w, h, 8, c, c)
        self.word(w / 2, h / 2, self._text, w - 12, self.C["sub"] if self.off else self.ink, self.size, True, "center")

    def configure(self, cnf=None, **kw):
        for k, a in (("text", "_text"), ("bg", "fill"), ("fg", "ink")):
            if k in kw:
                setattr(self, a, kw.pop(k))
        if "state" in kw:
            self.off = kw.pop("state") == "disabled"
            super().configure(cursor="arrow" if self.off else "hand2")
        r = super().configure(cnf, **kw) if cnf or kw else None
        self.draw()
        return r


class Choice(Skin):
    """여럿 가운데 하나 고르기"""

    def __init__(self, ui, master, opts, var, command=None, height=ROW, width=None, size=11):
        self.opts, self.var, self.size = opts, var, size
        super().__init__(ui, master, height, width, command)
        super().configure(cursor="hand2")
        var.trace_add("write", lambda *a: self.winfo_exists() and self.draw())

    def paint(self, w, h):
        self.box(0, 0, w, h, 8, self.C["field"], self.C["line"])
        n, m = len(self.opts), tkfont.Font(root=self, font=face(self.ui, self.size, "bold"))
        need = [m.measure(label) if n > 3 else 1 for _v, label in self.opts]       # 셋까지는 똑같은 폭, 더 많으면 글 길이에 맞춘 폭
        pad = (w - 6 - sum(need)) / n
        self.edges = [3 + round(sum(need[:i]) + pad * i) for i in range(n + 1)]
        for (v, label), a, b in zip(self.opts, self.edges, self.edges[1:]):
            on = self.var.get() == v
            if on:
                self.box(a, 3, b - a, h - 6, 6, *((OFF, OFF) if self.off else (ON, ON_LINE)))
            self.word((a + b) / 2, h / 2, label, b - a - 6, self.C["dim"] if self.off and not on else self.C["text"] if on and not self.off else self.C["sub"], self.size, on, "center")

    def dim(self, off):
        """쓰지 않을 때 흐리게"""
        self.off = off
        super().configure(cursor="arrow" if off else "hand2")
        self.draw()

    def click(self, e):
        self.var.set(self.opts[sum(e.x >= x for x in self.edges[1:-1])][0])
        if self.command:
            self.command()


class Switch(Skin):
    """연동 켜기·끄기. 늘 섹션 머리띠의 오른쪽 끝에 놓인다. 마우스를 올려 두면 지금 상태가 풍선으로 보인다"""

    def __init__(self, ui, master, var, command, tips=None):
        self.var, self.tips, self.tip, self._due = var, tips, None, None
        super().__init__(ui, master, 22, 44, command)
        var.trace_add("write", lambda *a: self.winfo_exists() and self.draw())
        self.bind("<Enter>", lambda e: self.wait(), add="+")
        for ev in ("<Leave>", "<ButtonPress-1>", "<Destroy>"):
            self.bind(ev, lambda e: self.hide(), add="+")

    def paint(self, w, h):
        on = bool(self.var.get())
        c = self.C["accent"] if on else "#3a4150"
        self.box(0, 0, w, h, h / 2, c, c)
        d, k = h - 6, "#ffffff" if on else "#c3c9d5"
        self.box(w - d - 3 if on else 3, 3, d, d, d / 2, k, k)

    def click(self, _e):
        self.var.set(not self.var.get())
        self.command()

    def wait(self):
        if self.tips and self._due is None and self.tip is None:
            self._due = self.after(450, self.show)

    def show(self):
        self._due = None
        if not self.winfo_ismapped():
            return
        top, text = self.winfo_toplevel(), self.tips[0 if self.var.get() else 1]
        w = tkfont.Font(root=self, font=face(self.ui, 10)).measure(text) + 24
        t = self.tip = Skin(self.ui, top, 28, w)
        t.configure(bg=self.C["card"])
        t.paint = lambda W, H: (t.box(0, 0, W, H, 7, "#0b0e13", ON_LINE), t.word(W / 2, H / 2, text, W, size=10, anchor="center"))
        t.place(x=self.winfo_rootx() - top.winfo_rootx() + self.winfo_width() - w, y=self.winfo_rooty() - top.winfo_rooty() + self.winfo_height() + 6)
        tk.Misc.tkraise(t)

    def hide(self):
        if self._due is not None:
            try:
                self.after_cancel(self._due)
            except (tk.TclError, ValueError):
                pass
            self._due = None
        t, self.tip = self.tip, None
        if t:
            try:
                t.destroy()
            except tk.TclError:
                pass


class Check(Skin):
    """체크박스. 글자를 눌러도 바뀐다"""
    SIZE = 18

    def __init__(self, ui, master, text, var, command, height=26):
        self.var, self._text = var, text
        w = tkfont.Font(root=master, font=face(ui, 10)).measure(text) + self.SIZE + 12
        super().__init__(ui, master, height, w, command)
        var.trace_add("write", lambda *a: self.winfo_exists() and self.draw())

    def paint(self, w, h):
        n, on, C = self.SIZE, bool(self.var.get()), self.C
        y = (h - n) // 2
        self.box(0, y, n, n, 5, C["accent"] if on else C["field"], C["accent"] if on else C["sub"] if self.hover else C["dim"])
        if on:
            pts = [(4.7, 9.4), (7.8, 12.4), (13.4, 6.2)]
            if self.ui.IS_MAC:
                self.create_line(*[v + d for p in pts for v, d in zip(p, (0, y))], fill=C["accent_ink"], width=2, capstyle="round", joinstyle="round")
            else:
                key = (str(self.tk), "check")
                if key not in Skin.images:
                    Skin.images[key] = tk.PhotoImage(master=self, data=line_png(n, pts, 2.2, C["accent_ink"]))
                self.create_image(0, y, anchor="nw", image=Skin.images[key])
        self.word(n + 9, h / 2, self._text, w - n - 9, size=10)

    def click(self, _e):
        self.var.set(not self.var.get())
        self.command()


class Picker(Skin):
    """목록에서 고르는 칸 (누르면 목록이 펼쳐진다). get · set · ["values"] · state는 콤보박스와 같다"""

    def __init__(self, ui, master, before=None):
        self._v, self._values, self.before, self.short = "", (), before, {}      # short = 칸에는 짧게 보일 이름
        super().__init__(ui, master, command=self.open)

    def paint(self, w, h):
        self.box(0, 0, w, h, 8, self.C["field"], self.C["dim"] if self.hover and not self.off else self.C["line"])
        self.word(11, h / 2, self.short.get(self._v, self._v), w - 40, self.C["sub"] if self.off else self.C["text"])
        x, y = w - 17, h / 2
        self.create_line(x - 4, y - 2, x, y + 2, x + 4, y - 2, fill=self.C["dim"] if self.off else self.C["sub"], width=2, capstyle="round")

    def open(self):
        if self.before:
            self.before()
        m = tk.Menu(self, tearoff=0, bg=self.C["card"], fg=self.C["text"], activebackground=ON, activeforeground=self.C["text"],
                    relief="flat", bd=0, font=face(self.ui, 11))
        for v in self._values:
            m.add_command(label=v, command=lambda v=v: self.set(v))
        try:
            m.tk_popup(self.winfo_rootx(), self.winfo_rooty() + self.winfo_height() + 2)
        finally:
            m.grab_release()

    def get(self):
        return self._v

    def set(self, v):
        self._v = v
        self.draw()

    def configure(self, cnf=None, **kw):
        if "values" in kw:
            self._values = tuple(kw.pop("values"))
        if "state" in kw:
            self.off = kw.pop("state") == "disabled"
            super().configure(cursor="arrow" if self.off else "hand2")
            self.draw()
        return super().configure(cnf, **kw) if cnf or kw else None

    def __setitem__(self, k, v):
        self.configure(**{k: v})

    def __getitem__(self, k):
        return self._values if k == "values" else self.cget(k)


class Shown(Skin):
    """고른 값을 보여 주는 칸 (누르면 고르는 창이 열린다)"""

    def __init__(self, ui, master, text, command):
        self._text = text
        super().__init__(ui, master, command=command)

    def paint(self, w, h):
        self.box(0, 0, w, h, 8, self.C["field"], self.C["dim"] if self.hover else self.C["line"])
        self.word(11, h / 2, self._text, w - 20)

    def configure(self, cnf=None, **kw):
        if "text" in kw:
            self._text = kw.pop("text")
            self.draw()
        return super().configure(cnf, **kw) if cnf or kw else None


class Field(Skin):
    """글을 넣는 칸. 입력칸은 .entry"""

    def __init__(self, ui, master, show=None):
        self.focus = False
        super().__init__(ui, master)
        C = ui.C
        e = self.entry = tk.Entry(self, bg=C["field"], fg=C["text"], insertbackground=C["text"], relief="flat", bd=0, highlightthickness=0,
                                  disabledbackground=C["field"], disabledforeground=C["sub"], font=face(ui, 11), show=show or "")
        e.bind("<FocusIn>", lambda ev: self.flag(focus=True))
        e.bind("<FocusOut>", lambda ev: self.flag(focus=False))

    def paint(self, w, h):
        self.box(0, 0, w, h, 8, self.C["field"], self.C["accent"] if self.focus else self.C["line"])
        self.create_window(11, h / 2, window=self.entry, anchor="w", width=w - 22, height=h - 10)

    def click(self, _e):
        self.entry.focus_set()


class Chip(Skin):
    """연결 상태 칸 (점: 회색 꺼짐 · 초록 정상 · 주황 대기 · 빨강 오류)"""

    def __init__(self, ui, master, title):
        self.title, self._key = title, ("off", "—")
        super().__init__(ui, master, 48)

    def set(self, state, text):
        if (state, text) != self._key:
            self._key = (state, text)
            self.draw()

    def paint(self, w, h):
        C, (state, text) = self.C, self._key
        self.box(0, 0, w, h, 8, C["field"], C["line"])
        self.word(11, 14, self.title, w - 18, C["sub"], 9)
        c = {"off": "#566075", "ok": C["green"], "wait": C["amber"], "err": C["red"]}[state]
        self.box(11, 29, 8, 8, 4, c, c)
        self.word(25, 33, text, w - 32, C["text"] if state != "off" else C["sub"], 11, True)


class Help(Skin):
    """머리띠의 물음표. 마우스를 올리면 설명이 뜨고, 누르면 열린 채로 있다가 다시 누르거나 다른 곳을 누르면 닫힌다 (터치 화면용)"""

    def __init__(self, ui, master, rows):
        self.rows, self.tip, self.pinned = rows, None, False
        super().__init__(ui, master, 20, 20, self.toggle)
        self.configure(bg=HEAD)
        self.bind("<Enter>", lambda e: self.show(), add="+")
        self.bind("<Leave>", lambda e: self.pinned or self.hide(), add="+")
        self.bind("<Destroy>", lambda e: self.hide())
        self.winfo_toplevel().bind("<ButtonPress-1>", self.outside, add="+")

    def paint(self, w, h):
        on = self.hover or self.pinned
        self.box(1, 1, 18, 18, 9, ON if on else PLAIN, ON_LINE if on else "#4a5264")
        self.word(10, 10, "?", 20, self.C["text"] if on else self.C["sub"], 9, True, "center")

    def toggle(self):
        self.pinned = not self.pinned
        self.show() if self.pinned else self.hide()

    def show(self):
        if self.tip:
            return
        top, card = self.winfo_toplevel(), self.master.master
        w, y = card.winfo_width() - 24, 13
        t = self.tip = Skin(self.ui, top, 10, w)
        f, items = face(self.ui, 10), []
        icon = max(tkfont.Font(root=self, font=(*f, "bold")).measure(k) for k, _d in self.rows) + 14
        for k, d in self.rows:                       # 왼쪽은 버튼 그림이나 줄 이름, 오른쪽은 하는 일
            items.append((14, y, k, (*f, "bold"), self.C["accent"], 0))
            n = tk.Label(top, text=d, font=f, wraplength=w - 28 - icon, justify="left", bd=0, padx=0, pady=0)
            items.append((14 + icon, y, d, f, self.C["text"], w - 28 - icon))
            y += n.winfo_reqheight() + 7
            n.destroy()
        h = y + 6

        def paint(_w, _h):
            t.box(0, 0, w, h, 8, "#0b0e13", ON_LINE)
            for x, yy, text, font, fill, wrap in items:
                t.create_text(x, yy, text=text, font=font, fill=fill, anchor="nw", width=wrap)
        t.paint = paint
        t.configure(height=h, bg=self.C["card"])
        x0, y0 = card.winfo_rootx() - top.winfo_rootx() + 12, self.master.winfo_rooty() - top.winfo_rooty()
        below = y0 + self.master.winfo_height() + 3
        t.place(x=x0, y=below if below + h <= top.winfo_height() else max(0, y0 - h - 3))
        tk.Misc.tkraise(t)

    def outside(self, e):
        if self.tip and e.widget is not self:
            self.hide()

    def hide(self):
        t, self.tip, self.pinned = self.tip, None, False
        if t:
            try:
                t.destroy()
            except tk.TclError:
                pass
        if self.winfo_exists():
            self.draw()


class Section:
    """이름이 붙은 묶음 하나: 머리띠 + 내용. right = 머리띠 오른쪽에 놓는 위젯을 만드는 함수, help = 물음표에 넣을 설명"""

    def __init__(self, ui, master, title, right=None, grow=False, help=None):
        C = ui.C
        self.outer = o = tk.Frame(master, bg=C["side"])
        o.pack(fill="both" if grow else "x", expand=grow, padx=EDGE, pady=(0, 9))
        h = self.head = Skin(ui, o, 32)
        h.pack(fill="x")
        self.right = right(h) if right else None
        self.help = Help(ui, h, help) if help else None

        def paint(w, ht):
            h.box(0, 0, w, ht + 14, 10, HEAD, C["line"])
            h.create_line(0, ht - 1, w, ht - 1, fill=C["line"])
            h.box(14, 9, 3, 14, 1.5, C["accent"], C["accent"])
            room = w - 44 - (self.right.winfo_reqwidth() + 12 if self.right else 0)
            t = h.word(26, ht / 2, title, room, size=12, bold=True)
            if self.help:
                h.create_window(h.bbox(t)[2] + 7, ht / 2, window=self.help, anchor="w")
            if self.right:
                h.create_window(w - INSET, ht / 2, window=self.right, anchor="e")
        h.paint = paint
        self.wrap = tk.Frame(o, bg=C["line"])
        self.wrap.pack(fill="both", expand=grow)
        self.body = tk.Frame(self.wrap, bg=C["card"])
        self.body.pack(fill="both", expand=True, padx=1)
        self.body.columnconfigure(0, minsize=LABEL)
        self.body.columnconfigure(1, weight=1)
        foot = self.foot = Skin(ui, o, 11)
        foot.pack(fill="x")
        foot.paint = lambda w, ht: foot.box(0, -20, w, ht + 20, 10, C["card"], C["line"])
        self.ui, self.n = ui, 0

    def row(self, label, widget, side=None, first=False):
        """이름표 + 칸 (+ 오른쪽 버튼). 줄마다 높이와 자리가 같다. 돌려주는 것: 숨길 때 쓸 위젯들"""
        C, n = self.ui.C, self.n
        top = 10 if n == 0 else GAP
        lb = tk.Label(self.body, text=label, bg=C["card"], fg=C["sub"], font=face(self.ui, 10), anchor="w")
        lb.grid(row=n, column=0, sticky="w", padx=(15, 8), pady=(top, 0))
        widget.grid(row=n, column=1, columnspan=1 if side else 2, sticky="ew", padx=(0, 0 if side else 15), pady=(top, 0))
        out = [lb, widget]
        if side:
            side.grid(row=n, column=2, sticky="e", padx=(6, 15), pady=(top, 0))
            out.append(side)
        self.n += 1
        return out

    def check(self, label, var, command, opts=None, pick=None):
        """'조작할 때 보이기' 줄: 세 섹션이 같은 모양. 위쪽 칸들과는 가는 선으로 나눈다"""
        C, ui = self.ui.C, self.ui
        self.wide(tk.Frame(self.body, bg=C["line"], height=1), 10)
        f = self.wide(tk.Frame(self.body, bg=C["card"]), 8)
        Check(ui, f, label, var, command).pack(side="left")
        if opts:
            ch = Choice(ui, f, opts, pick, command, height=26, width=150, size=10)
            ch.pack(side="right")

            def dim(*_a):
                if ch.winfo_exists():
                    ch.dim(not var.get())
            var.trace_add("write", dim)
            dim()

    def wide(self, widget, top=GAP):
        widget.grid(row=self.n, column=0, columnspan=3, sticky="ew", padx=15, pady=(10 if self.n == 0 else top, 0))
        self.n += 1
        return widget


class Panel:
    """App에 더해지는 것: 왼쪽 패널 만들기"""

    def build_panel(self, cfg, cues, cue_default, cue_before, extra, keys):
        """cues = 큐 프로그램 (키, 이름), extra = (어느 큐 프로그램일 때, 이름표, 처음 값, 가림 글자) 추가 칸, keys = 발표 프로그램"""
        ui, C, root, L = self.ui, self.ui.C, self.root, self._scroller()
        cfg0 = {}

        # ---- 머리글 한 줄: 그림 · 이름 · 버전 / 언어. 이름과 버전은 글자 밑선을 맞춘다
        hdr = tk.Frame(L, bg=C["side"])
        hdr.pack(fill="x", padx=EDGE, pady=(12, 10))
        H = 36
        top = self.brand = tk.Canvas(hdr, width=10, height=H, bg=C["side"], highlightthickness=0, bd=0)
        top.pack(side="left", fill="x", expand=True)
        try:
            self._logo = tk.PhotoImage(data=ui.LOGO_PNG)      # 앱 아이콘과 같은 그림 (assets/GoMix.svg)
            top.create_image(H / 2, H / 2, image=self._logo)
        except Exception:
            ui.rrect(top, 1, 1, H - 1, H - 1, 8, fill="#0E223D", outline="")
        x, base = H + 10, round(H / 2 + root.winfo_fpixels("19p") * .36)      # 대문자 높이의 가운데가 그림 가운데에 오게
        for text, size, bold, ink, gap in ((tr(ui.NAME_KO, ui.NAME_EN), 19, "bold", C["text"], 8), (f"v{ui.APP_VERSION}", 10, "normal", C["sub"], 0)):
            f = tkfont.Font(root=root, font=face(ui, size, bold))
            top.create_text(x, base - f.metrics("ascent"), text=text, font=face(ui, size, bold), fill=ink, anchor="nw")
            x += f.measure(text) + gap
        self.lang = tk.StringVar(value=ui.LANG)
        Choice(ui, hdr, [("ko", "한"), ("en", "EN")], self.lang, self.set_lang, height=28, width=72, size=10).pack(side="right")

        # 새 버전 알림 자리 (새 버전이 있을 때만 보인다. 창을 새로 띄우거나 앞으로 가져오지 않음)
        self.update_found = None
        self.update_bar = tk.Frame(L, bg=C["card"], highlightthickness=1, highlightbackground=C["accent2"])
        self._update_after = hdr

        # ---- 1. 연동 상태
        def state(h):
            f = tk.Frame(h, bg=HEAD)
            self.batt_box = tk.Frame(f, bg=HEAD)              # 배터리 값을 알 때만 보인다
            self.bicon = ui.BatteryIcon(self.batt_box)
            self.bicon.pack(side="left")
            self.batt = tk.Label(self.batt_box, text="", bg=HEAD, fg=C["text"], font=face(ui, 10))
            self.batt.pack(side="left", padx=(2, 14))
            self.sdot = tk.Canvas(f, width=14, height=14, bg=HEAD, highlightthickness=0)
            self.sdot.pack(side="left")
            self.stitle = tk.Label(f, text="", bg=HEAD, fg=C["text"], font=face(ui, 11, "bold"))
            self.stitle.pack(side="left", padx=(6, 0))
            return f
        s = self._state_sec = Section(ui, L, tr("연동 상태", "Link status"), state)
        chips = s.wide(tk.Frame(s.body, bg=C["card"]))
        self.chip_ctl, self.chip_x18, self.chip_ql = (Chip(ui, chips, t) for t in (tr("컨트롤러", "Controller"), tr("믹서", "Mixer"), tr("큐 프로그램", "Cue app")))
        for k, c in enumerate((self.chip_ctl, self.chip_x18, self.chip_ql)):
            c.grid(row=0, column=k, sticky="ew", padx=(6 if k else 0, 0))
            chips.columnconfigure(k, weight=1, uniform="chip")
        self.btn = s.wide(Button(ui, s.body, tr("▶   연동 시작", "▶   Start link"), self.toggle, C["accent"], C["accent_ink"], 44, size=13), 10)

        # ---- 2. 장비 연동
        old = cfg.get("qlab_front")                 # 3.0까지의 '자동 화면 전환'. 쓰던 사람은 하던 대로 옮긴다 (슬라이드는 늘 앞에 남았다)
        first = {"show_dev": True, "show_cue": False, "show_slide": False} if old is None else {"show_dev": bool(old), "show_cue": bool(old), "show_slide": True}
        self.show_dev, self.show_cue, self.show_slide = (tk.BooleanVar(value=bool(cfg.get(k, v))) for k, v in first.items())
        self.front_target = tk.StringVar(value=cfg.get("front_target", "app"))
        show = tr("조작할 때 보이기", "Show when used")

        def pane(h):
            f = tk.Frame(h, bg=HEAD)
            self.sim_btn = Button(ui, f, "", self.flip_faders, height=24, width=92, size=10)
            self.sim_btn.pack()
            return f
        s = Section(ui, L, tr("장비 연동", "Devices"), pane, help=[
            (show, tr("체크하면 페이더나 노브를 움직일 때 GoMix의 페이더 화면이 앞에 보입니다. 믹서 앱을 고르면 X-AIR Edit 같은 앱이 보입니다",
                      "When ticked, moving a fader or knob shows GoMix's fader view. Pick Mixer app to show an app such as X-AIR Edit"))])
        self.dev = Picker(ui, s.body, self.list_inputs)
        self.dev.short[str(ui.BT_LABEL)] = tr("SMC-Mixer 블루투스", "SMC-Mixer Bluetooth")
        s.row(tr("컨트롤러", "Controller"), self.dev, Button(ui, s.body, tr("등록", "Register"), self.open_controllers, width=SIDE))
        self.mix_btn = Shown(ui, s.body, self.mixer_label(), self.open_mixers)
        s.row(tr("믹서", "Mixer"), self.mix_btn, Button(ui, s.body, tr("고르기", "Choose"), self.open_mixers, width=SIDE))
        f = Field(ui, s.body)
        self.ip = f.entry
        self.ip.insert(0, cfg.get("ip", "192.168.1.1"))
        s.row(tr("믹서 IP", "Mixer IP"), f, Button(ui, s.body, tr("찾기", "Search"), self.search_mixers, width=SIDE))
        s.check(show, self.show_dev, self.set_shows, [("app", "GoMix"), ("xair", tr("믹서 앱", "Mixer app"))], self.front_target)

        # ---- 3. 큐 프로그램
        self.qlab_on = tk.BooleanVar(value=bool(cfg.get("qlab", False)))
        ca = cfg.get("cue_app")
        if ca not in dict(cues):                   # 처음 쓰면 GoPause. 전부터 큐 연동을 켜고 쓰던 사람은 쓰던 프로그램 그대로
            ca = cue_before if cfg.get("qlab") else cue_default
            cfg0["cue_app"] = ca
        self.cue_app = tk.StringVar(value=ca)
        s = Section(ui, L, tr("큐 프로그램", "Cue app"), lambda h: self._onoff(h, self.qlab_on, self.toggle_qlab), help=[
            ("▶", tr("GO, 다음 큐 실행", "GO, run the next cue")), ("■", tr("일시정지", "Pause")), ("●", tr("전체 정지", "Stop all")),
            ("◀◀ ▶▶", tr("큐 고르기", "Pick a cue")),
            (show, tr("체크하면 큐 버튼을 누를 때 고른 큐 프로그램이 앞에 보입니다. 풀면 보던 화면 그대로 큐만 실행합니다",
                      "When ticked, cue buttons show the cue app. Otherwise cues run and your screen stays as it is")),
            (tr("토글", "Toggle"), tr("끄면 큐 버튼이 동작하지 않습니다", "When off, the cue buttons do nothing"))])
        s.row(tr("프로그램", "App"), Choice(ui, s.body, cues, self.cue_app, self.set_cue_app))
        self._cue_extra, label, value, hide = extra
        f = Field(ui, s.body, hide)
        self.qlab_pw = f.entry
        self.qlab_pw.insert(0, value)
        self._cue_row = s.row(label, f)
        self.cue_field = f
        s.check(show, self.show_cue, self.set_shows)
        self.show_cue_row()

        # ---- 4. 프리젠테이션
        self.slide_on = tk.BooleanVar(value=bool(cfg.get("slide", True)))      # 전에는 늘 켜져 있었으므로 처음 값은 켜짐
        Desk.slides = self.slide_on.get()
        s = Section(ui, L, tr("프리젠테이션", "Presentation"), lambda h: self._onoff(h, self.slide_on, self.toggle_slide), help=[
            ("◀ ▶", tr("슬라이드 이전, 다음", "Previous and next slide")),
            (tr("자동", "Auto"), tr("맨 앞의 프로그램, GoMix가 앞이면 직전에 쓰던 프로그램의 슬라이드를 넘깁니다", "The app in front, or the one you used before GoMix")),
            (show, tr("체크하면 ◀ ▶를 누를 때 발표 창이 앞에 남습니다. 풀면 넘긴 뒤 보던 화면으로 돌아옵니다",
                      "When ticked, the presentation stays in front after ◀ ▶. Otherwise your screen comes back")),
            (tr("토글", "Toggle"), tr("끄면 ◀ ▶를 눌러도 키를 보내지 않습니다", "When off, ◀ ▶ send no keys"))])
        s.row(tr("프로그램", "App"), Choice(ui, s.body, keys, self.key_target, self.set_key_target))
        s.check(show, self.show_slide, self.set_shows)
        self.sim.trace_add("write", self.name_faders)
        self.name_faders()
        self.set_shows()

        # ---- 5. 활동 로그
        self.log_open = tk.BooleanVar(value=bool(cfg.get("log_open", True)))

        def tools(h):
            f = tk.Frame(h, bg=HEAD)
            self.log_btn = Button(ui, f, "", self.fold_log, height=24, width=54, size=10)
            self.log_btn.pack(side="right")
            Button(ui, f, tr("지우기", "Clear"), self.clear_log, height=24, width=54, size=10).pack(side="right", padx=(0, 6))
            return f
        s = self._log_sec = Section(ui, L, tr("활동 로그", "Activity log"), tools, grow=True)
        s.outer.pack_configure(pady=(0, 4))
        self.maker = tk.Label(L, text=tr("제작 이슈타 (issuuta)", "Made by issuuta"), bg=C["side"], fg=C["dim"], font=face(ui, 8), bd=0, padx=0, pady=0)
        self.maker.pack(side="bottom", pady=(0, 5), before=s.outer)
        s.body.rowconfigure(0, weight=1)
        self.log = tk.Text(s.body, height=2, width=10, state="disabled", font=face(ui, 9, mono=True), bg=C["card"], fg="#aab3c3", relief="flat", bd=0, padx=0, pady=0,
                           wrap="word", highlightthickness=0, insertbackground=C["text"], selectbackground="#2a3344")
        self.log.grid(row=0, column=0, columnspan=3, sticky="nsew", padx=15, pady=(10, 0))
        self.log.tag_configure("err", foreground="#f87171")
        self.log.tag_configure("ok", foreground=C["accent"])
        self.log.tag_configure("dim", foreground=C["sub"])
        self.show_log()
        if cfg0:
            ui.save_settings(cfg0)

    def _scroller(self):
        """왼쪽 패널 자리. 창이 낮으면 패널만 스크롤되고, 평소에는 활동 로그가 남는 공간을 채운다"""
        ui, C, root = self.ui, self.ui.C, self.root
        self.left = tk.Frame(root, bg=C["side"], width=ui.SIDEBAR_W)
        self.left.pack(side="left", fill="y")
        self.left.pack_propagate(False)
        tk.Frame(self.left, bg=C["line"], width=1).pack(side="right", fill="y")
        cv = self._lsc = tk.Canvas(self.left, bg=C["side"], highlightthickness=0, bd=0)
        cv.pack(fill="both", expand=True)
        L = tk.Frame(cv, bg=C["side"])
        win = cv.create_window(0, 0, window=L, anchor="nw")

        def fit(_e=None):
            w, h, need = cv.winfo_width(), cv.winfo_height(), L.winfo_reqheight()
            cv.itemconfigure(win, width=w, height=max(h, need))
            cv.configure(scrollregion=(0, 0, w, max(h, need)))
            if need <= h:
                cv.yview_moveto(0)

        def wheel(e):
            if L.winfo_reqheight() <= cv.winfo_height() or str(e.widget).startswith(str(self.log)):
                return
            if getattr(e, "num", 0) in (4, 5):
                step = -1 if e.num == 4 else 1
            else:
                step = -e.delta if ui.IS_MAC else -int(e.delta / 120)
            cv.yview_scroll(step, "units")

        cv.bind("<Configure>", fit)
        L.bind("<Configure>", fit)
        evs = ("<MouseWheel>", "<Button-4>", "<Button-5>")
        self.left.bind("<Enter>", lambda e: [root.bind_all(v, wheel) for v in evs])
        self.left.bind("<Leave>", lambda e: [root.unbind_all(v) for v in evs])
        self.right = tk.Frame(root, bg=C["bg"])
        self.right.pack(side="left", fill="both", expand=True)
        return L

    def show_battery(self):
        """배터리: 값을 알 때만 상태 옆에 보이고, 알 수 없는 까닭은 활동 로그에 한 번 남긴다"""
        ui, C = self.ui, self.ui.C
        link = self.inp if isinstance(self.inp, ui.BleLink) else None
        pct, charging, why = None, False, None
        if link is not None:
            pct = link.battery
            charging = pct is not None and self.usb_plugged()
            if link.battery_supported is False:
                why = tr("이 기기는 배터리 정보를 알려 주지 않음", "this device does not report its battery")
        elif self.bridge is not None and "smc" in self.dev_name.lower():
            charging = True
            if self.probe is not None:
                pct = self.probe.battery
                why = self.probe.status if self.probe.status not in (tr("확인 중…", "checking…"), "ok") else None
            else:
                why = self._batt_note
        if self.bridge is None and link is None:
            self._batt_why = None
        elif why and pct is None and why != getattr(self, "_batt_why", None):
            self._batt_why = why
            self.write(tr(f"[안내] 배터리: {why}", f"[Info] Battery: {why}"))
        key = (pct, charging)
        if key == self._batt_key:
            return
        self._batt_key = key
        if pct is None:
            self.batt_box.pack_forget()
        else:
            self.bicon.set(pct, charging)
            self.batt.configure(text=f"{pct}%", fg=C["red"] if pct <= 20 and not charging else C["text"])
            self.batt_box.pack(side="left", before=self.sdot)
        self._state_sec.head.draw()

    def _onoff(self, h, var, command):
        """머리띠 오른쪽 끝의 연동 토글"""
        w = Switch(self.ui, h, var, command, (tr("연동 켜짐", "Link on"), tr("연동 꺼짐", "Link off")))
        w.configure(bg=HEAD)
        return w

    def toggle_slide(self):
        """프리젠테이션 연동 켜기/끄기 (연동 중에도 바로)"""
        Desk.slides = bool(self.slide_on.get())
        self.ui.save_settings({"slide": Desk.slides})
        self.write(tr("프리젠테이션 연동 켜짐 → ◀ ▶가 슬라이드를 넘깁니다", "Presentation link turned on → ◀ ▶ change slides") if Desk.slides
                   else tr("프리젠테이션 연동 꺼짐", "Presentation link off"))

    def list_inputs(self):
        """컨트롤러 목록을 펼칠 때마다 지금 꽂힌 것을 다시 읽는다"""
        self.dev["values"] = self.inputs() + [str(self.ui.BT_LABEL)]

    def search_mixers(self):
        self.open_mixers()
        self.win_mix.search()

    def show_cue_row(self):
        """고른 큐 프로그램에 필요한 칸만 보인다 (MultiPlay 포트 · QLab 암호)"""
        for w in self._cue_row:
            w.grid() if self.cue_app.get() == self._cue_extra else w.grid_remove()

    def flip_faders(self):
        self.sim.set(not self.sim.get())
        self.toggle_sim()

    def open_faders(self):
        """'조작할 때 보이기'에 체크했으면 접어 둔 페이더 화면도 연다"""
        if not self.sim.get():
            self.flip_faders()

    def name_faders(self, *_a):
        if self.sim_btn.winfo_exists():
            self.sim_btn.configure(text=tr("페이더 접기", "Hide faders") if self.sim.get() else tr("페이더 펴기", "Show faders"))

    def fold_log(self):
        self.log_open.set(not self.log_open.get())
        self.ui.save_settings({"log_open": bool(self.log_open.get())})
        self.show_log()

    def show_log(self):
        s, on = self._log_sec, self.log_open.get()
        self.log_btn.configure(text=tr("접기", "Hide") if on else tr("펴기", "Show"))
        if on:
            s.wrap.pack(fill="both", expand=True, before=s.foot)
        else:
            s.wrap.pack_forget()
        s.outer.pack_configure(fill="both" if on else "x", expand=on)

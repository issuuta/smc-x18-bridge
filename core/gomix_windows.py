# -*- coding: utf-8 -*-
"""GoMix 새 창: 컨트롤러 등록 · 믹서 고르기 (윈도우용·맥용이 함께 쓴다)"""
import math
import queue
import struct
import threading
import time
import tkinter as tk
import zlib
from tkinter import filedialog

import gomix_mixers as mixers
import gomix_surface as surface


def tr(ko, en):          # 앱이 켜질 때 앱의 tr로 바뀐다
    return ko


# ---------------------------------------------------------------- 매끈한 모서리: 윈도우의 Tk는 곡선을 계단처럼 그려서, 그림으로 만들어 얹는다
def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def _png(w, h, rows):
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + \
        chunk(b"IDAT", zlib.compress(b"".join(b"\0" + r for r in rows), 1)) + chunk(b"IEND", b"")


def mac_rr(cv, x, y, w, h, r, fill=None, line=None, lw=1, tags=()):
    """맥용 둥근 칸. 맥의 Tk는 곡선 다각형의 점을 정수로 깎아 모서리가 각져 보이므로, 매끈하게 그려지는 원과 네모를 이어서 그린다.
    (그림으로 그리면 레티나 화면에서 흐려진다)"""
    def solid(x, y, w, h, r, c):
        r = max(0, int(min(round(r), w // 2, h // 2)))
        d = 2 * r
        kw = {"fill": c, "outline": "", "width": 0, "tags": tags}
        if r:
            for a in {x, x + w - d}:
                for b in {y, y + h - d}:
                    cv.create_oval(a, b, a + d, b + d, **kw)
        if h > d:
            cv.create_rectangle(x, y + r, x + w, y + h - r, **kw)
        if r and w > d:
            cv.create_rectangle(x + r, y, x + w - r, y + h, **kw)
    lw = max(1, int(round(lw)))
    if fill:
        solid(x, y, w, h, r, line or fill)
        if line and line != fill:
            solid(x + lw, y + lw, w - 2 * lw, h - 2 * lw, r - lw, fill)
    elif line:                                       # 테두리만
        r = int(round(max(0, min(r, w / 2, h / 2))))
        d, e = 2 * r, lw / 2
        x1, y1, x2, y2 = x + e, y + e, x + w - e, y + h - e
        for a, b, st in ((x1, y1, 90), (x2 - d, y1, 0), (x1, y2 - d, 180), (x2 - d, y2 - d, 270)) if r else ():
            cv.create_arc(a, b, a + d, b + d, start=st, extent=90, style="arc", outline=line, width=lw, tags=tags)
        for p in ((x1 + r, y1, x2 - r, y1), (x1 + r, y2, x2 - r, y2), (x1, y1 + r, x1, y2 - r), (x2, y1 + r, x2, y2 - r)):
            cv.create_line(*p, fill=line, width=lw, tags=tags)


def rr_png(w, h, r, fill, line, lw):
    """둥근 사각형 그림 (w×h, 모서리 r, 테두리 lw)"""
    r = min(r, w / 2, h / 2)
    f, o = _hex(fill) if fill else None, _hex(line) if line else None
    e = min(w // 2, int(r) + 2)

    def px(x, y):
        qx, qy = abs(x + 0.5 - w / 2) - (w / 2 - r), abs(y + 0.5 - h / 2) - (h / 2 - r)
        d = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r
        a = min(1.0, max(0.0, 0.5 - d))
        if o is None:
            return bytes((*f, round(a * 255))) if f else b"\0\0\0\0"
        k = min(1.0, max(0.0, 0.5 - (d + lw)))           # 안쪽 칠의 비율
        if f is None:
            return bytes((*o, round(a * (1 - k) * 255)))
        return bytes((*(round(o[i] + (f[i] - o[i]) * k) for i in range(3)), round(a * 255)))

    def row(y):
        left = [px(x, y) for x in range(e)]
        return b"".join(left) + px(w // 2, y) * (w - 2 * e) + b"".join(reversed(left))
    top = [row(y) for y in range(min(h // 2, int(r) + 2))]
    mid = [row(h // 2)] * (h - 2 * len(top))
    return _png(w, h, top + mid + top[::-1])


def line_png(size, pts, lw, col):
    """꺾은선 그림 (체크 표시). 끝과 꺾이는 곳이 둥글다"""
    c, rows = _hex(col), []

    def far(x, y, a, b):
        (ax, ay), (bx, by) = a, b
        t = min(1.0, max(0.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        return math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))
    for y in range(size):
        rows.append(b"".join(bytes((*c, round(255 * min(1.0, max(0.0, 0.5 + lw / 2 - min(far(x + .5, y + .5, a, b) for a, b in zip(pts, pts[1:])))))))
                             for x in range(size)))
    return _png(size, size, rows)


def ring_png(size, r, lw, v, col, base):
    """노브 둘레의 값 고리"""
    c, on, off, rows = size / 2, _hex(col), _hex(base), []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            a = min(1.0, max(0.0, 0.5 - (abs(math.hypot(dx, dy) - r) - lw / 2)))
            ang = math.degrees(math.atan2(dx, -dy))
            row += bytes((*(on if ang <= -135 + 270 * v else off), round(a * 255) if abs(ang) <= 135 else 0))
        rows.append(bytes(row))
    return _png(size, size, rows)


class Pane:
    """캔버스 하나에 그리는 창. 시안과 같은 1440×900 좌표로 그리고, 화면에 맞춰 줄인다."""
    W, H, TITLE = 1440, 900, ("", "")
    images = {}

    def __init__(self, app):
        self.app, self.ui, self.C = app, app.ui, app.ui.C
        top = self.top = tk.Toplevel(app.root)
        top.withdraw()
        top.title("GoMix  ·  " + tr(*self.TITLE))
        top.configure(bg=self.C["bg"])
        top.resizable(False, False)
        sw, sh = top.winfo_screenwidth(), top.winfo_screenheight()
        self.k = max(0.62, min(0.86, (sw - 60) / self.W, (sh - 110) / self.H))
        w, h = round(self.W * self.k), round(self.H * self.k)
        x = max(0, min(sw - w, app.root.winfo_rootx() + (app.root.winfo_width() - w) // 2))
        y = max(0, min(sh - h - 70, app.root.winfo_rooty() + (app.root.winfo_height() - h) // 2))
        top.geometry(f"{w}x{h}+{x}+{y}")
        self.cv = tk.Canvas(top, width=w, height=h, bg=self.C["bg"], highlightthickness=0, bd=0)
        self.cv.pack()
        self.hits, self.over, self.alive, self.boxes = [], None, True, {}
        self.cv.bind("<Button-1>", self.click)
        self.cv.bind("<Motion>", self.move)
        top.bind("<Escape>", lambda e: self.close())
        top.protocol("WM_DELETE_WINDOW", self.close)

    def show(self):
        self.draw()
        self.top.deiconify()
        self.top.lift()
        self.top.focus_force()

    def close(self):
        if self.alive:
            self.alive = False
            try:
                self.top.destroy()
            except tk.TclError:
                pass

    # --- 그리기 도구 (시안 좌표)
    def px(self, v):
        return round(v * self.k)

    def img(self, key, make):
        """그림은 한 번만 만든다"""
        key = (str(self.top.tk), *key)
        if key not in Pane.images:
            Pane.images[key] = tk.PhotoImage(master=self.app.root, data=make())
        return Pane.images[key]

    def rr(self, x, y, w, h, r=0, fill=None, line=None, lw=1.0, tag="all_"):
        a, b, c, d = self.px(x), self.px(y), max(2, self.px(w)), max(2, self.px(h))
        fill, line = fill or None, line or None
        if self.ui.IS_MAC:
            return mac_rr(self.cv, a, b, c, d, r * self.k, fill, line, lw, tag)
        rr = r * self.k
        return self.cv.create_image(a, b, anchor="nw", tags=tag, image=self.img((c, d, rr, fill, line, lw), lambda: rr_png(c, d, rr, fill, line, lw)))

    def dot(self, x, y, r, fill=None, line=None, lw=1.0, tag="all_"):
        return self.rr(x - r, y - r, 2 * r, 2 * r, r, fill, line, lw, tag)

    def font(self, size, bold=False):
        return (self.ui.FONT_UI, -max(10, round(size * self.k)), "bold" if bold else "normal")

    def text(self, x, y, s, size=14, fill=None, bold=False, anchor="w", tag="all_", width=0):
        """y = 글자 가운데"""
        return self.cv.create_text(self.px(x), self.px(y), text=s, font=self.font(size, bold), fill=fill or self.C["text"], anchor=anchor,
                                   tags=tag, width=self.px(width) if width else 0, justify="left")

    def fit(self, item, width):
        """칸보다 긴 글은 줄여서 …"""
        s = self.cv.itemcget(item, "text")
        while s and self.cv.bbox(item)[2] - self.cv.bbox(item)[0] > self.px(width):
            s = s[:-1]
            self.cv.itemconfigure(item, text=s.rstrip() + "…")
        return item

    def line(self, x1, y1, x2, y2, fill=None, w=1, tag="all_"):
        return self.cv.create_line(self.px(x1), self.px(y1), self.px(x2), self.px(y2), fill=fill or self.C["line"], width=w, tags=tag, capstyle="round")

    def right(self, item):
        """그린 글의 오른쪽 끝 (시안 좌표)"""
        return self.cv.bbox(item)[2] / self.k

    def button(self, x, y, w, h, label, fn, fill="#262c38", ink=None, size=15, r=11, line=None, bold=True):
        hot = self.over == (x, y)
        self.rr(x, y, w, h, r, self.ui.shade(fill, 0.1) if hot and fill else fill, line)
        self.text(x + w / 2, y + h / 2, label, size, ink, bold, "center")
        self.hit(x, y, w, h, fn, hover=True)

    def toggle(self, x, y, on, fn):
        self.rr(x, y, 42, 22, 11, self.C["accent"] if on else "#2b313d")
        self.dot(x + (31 if on else 11), y + 11, 8, "#ffffff" if on else "#c3c9d5")
        self.hit(x - 6, y - 6, 54, 34, fn)

    def fader(self, x, y1, y2, v, col, cap="#d3d8e1", w=34, h=22, tag="all_"):
        self.rr(x - 3.5, y1, 7, y2 - y1, 3.5, "#07090c", "#232937", tag=tag)
        y = y2 - v * (y2 - y1)
        self.cv.create_rectangle(self.px(x - 1.7), self.px(y), self.px(x + 1.7), self.px(y2), fill=col, outline="", tags=tag)
        self.rr(x - w / 2 + 1.5, y - h / 2 + 3, w, h, 5, "#05060a", tag=tag)
        self.rr(x - w / 2, y - h / 2, w, h, 5, cap, tag=tag)
        for d in (-6, 6):
            self.line(x - w / 2 + 6, y + d, x + w / 2 - 6, y + d, self.ui.shade(cap, -0.22), tag=tag)
        self.line(x - w / 2 + 3, y, x + w / 2 - 3, y, "#0a0c10", 2, tag=tag)

    def knob(self, x, y, r, v, col):
        n = max(20, self.px((r + 9) * 2))
        self.cv.create_image(self.px(x), self.px(y), tags="all_", image=self.img((n, r, round(v, 2), col), lambda: ring_png(n, (r + 5) * self.k, 3.2, v, col, "#262c3a")))
        self.dot(x, y, r, "#262c3a", "#363f52")
        self.dot(x, y, r * .7, "#1b202b")
        a = math.radians(-135 + 270 * v)
        self.line(x + r * .2 * math.sin(a), y - r * .2 * math.cos(a), x + r * .9 * math.sin(a), y - r * .9 * math.cos(a), "#ffffff", 2)

    def entry(self, name, x, y, w, value="", on_change=None, size=16, hide=False):
        """글 넣는 칸 (다시 그려도 쓰던 글이 남는다)"""
        C = self.C
        if not name.startswith("q"):
            self.rr(x, y, w, 44, 10, C["field"], C["line"])
        if name not in self.boxes:
            var = tk.StringVar(value=value)
            e = tk.Entry(self.cv, textvariable=var, bg=C["field"], fg=C["text"], insertbackground=C["text"], relief="flat", bd=0, highlightthickness=0,
                         font=self.font(size))
            if on_change:
                var.trace_add("write", lambda *a: on_change(var.get()))
            self.boxes[name] = (e, var)
        e, _v = self.boxes[name]
        if hide and not e.get() and self.top.focus_get() is not e:
            return e
        self.cv.create_window(self.px(x + 14), self.px(y + 22), window=e, anchor="w", width=self.px(w - 28), tags="all_")
        return e

    def value(self, name):
        return self.boxes[name][1].get()

    def drop_entry(self, name):
        if name in self.boxes:
            self.boxes.pop(name)[0].destroy()

    def hit(self, x, y, w, h, fn, hover=False):
        self.hits.append((x, y, x + w, y + h, fn, (x, y) if hover else None))

    def find(self, e):
        x, y = e.x / self.k, e.y / self.k
        for a, b, c, d, fn, hv in reversed(self.hits):
            if a <= x <= c and b <= y <= d:
                return fn, hv
        return None, None

    def click(self, e):
        self.cv.focus_set()
        self.at = (e.x_root, e.y_root)
        fn, _ = self.find(e)
        if fn:
            fn()

    def move(self, e):
        fn, hv = self.find(e)
        self.cv.configure(cursor="hand2" if fn else "")
        if hv != self.over:
            self.over = hv
            self.draw()

    def menu(self, items):
        """누른 자리에 고르는 목록 → [(이름, 할 일)]"""
        C = self.C
        m = tk.Menu(self.top, tearoff=0, bg=C["card"], fg=C["text"], activebackground=C["accent2"], activeforeground="#ffffff", bd=0, font=self.font(15))
        for name, fn in items:
            m.add_separator() if name is None else m.add_command(label=name, command=fn, state="normal" if fn else "disabled")
        self._menu = m
        try:
            m.tk_popup(*self.at)
        finally:
            m.grab_release()

    def frame(self, sub):
        """공통 머리글"""
        self.cv.delete("all")
        self.hits = []
        self.rr(26, 20, 36, 36, 8, "#0E223D")
        lg = getattr(self.app, "_logo", None)
        if lg:
            self.cv.create_image(self.px(44), self.px(38), image=lg)
        t = self.text(82, 38, tr(*self.TITLE), 21, bold=True)
        self.text(self.right(t) + 14, 39, tr(*sub), 14, self.C["sub"])
        self.line(0, 76, self.W, 76)

    def draw(self):
        raise NotImplementedError


# ================================================================ 컨트롤러 등록
class Controllers(Pane):
    TITLE = ("컨트롤러", "Controllers")
    PLACE_COL = {"bank": "accent", "aux": "amber", "fx": "orange", "lr": "purple", "none": "dim"}

    def __init__(self, app):
        super().__init__(app)
        self.learn, self.port, self.inp = None, None, None
        self.q = queue.Queue()
        self.note = ""
        self.ports, self.ports_t = [], 0.0
        self.scan_ports()
        cur = app.store.for_port(app.dev.get()) if app.dev.get() != str(self.ui.BT_LABEL) else None
        self.pick(cur or surface.PRESET["smc-mixer"], draw=False)
        self.poll()

    # --- 고르기
    def pick(self, p, draw=True):
        """목록에서 고른 컨트롤러를 보여 줌 (미리 만든 설정은 보기만, '쓰기'를 누르면 내 것으로)"""
        self.stop_learn()
        self.prof, self.saved = p.copy(preset=p.preset), not p.preset
        self.prof.preset, self.prof.note = p.preset, p.note
        self.drop_entry("name")
        self.note = ""
        if draw:
            self.draw()

    def scan_ports(self):
        self.ports, self.ports_t = self.app.inputs(), time.monotonic()

    def plugged(self, p):
        return next((n for n in self.ports if p.fits(n)), None)

    def state(self, p):
        """(글, 색 이름)"""
        app = self.app
        port = self.plugged(p)
        if app.inp is not None:
            if any(x.bridge.prof.id == p.id for x in app.extras) or app.bridge is not None and app.bridge.prof.id == p.id:
                return tr("쓰는 중", "In use"), "green"
        if p.id in app.store.off:
            return tr("쓰지 않음", "Not used"), "sub"
        return (tr("꽂혀 있음", "Plugged in"), "mint") if port else (tr("꺼져 있음", "Not found"), "sub")

    # --- 배우기
    def ask_port(self):
        self.scan_ports()
        if not self.ports:
            self.say(tr("미디 컨트롤러가 보이지 않습니다. USB로 꽂고 다시 누르십시오", "No MIDI controller found. Plug one in and try again"))
            return
        self.menu([(n, lambda n=n: self.start_learn(n)) for n in self.ports] + [(None, None), (tr("파일에서 불러오기…", "Load from a file…"), self.load)])

    def start_learn(self, port):
        self.stop_learn()
        app = self.app
        from gomix_app import port_key
        key = port_key(port)
        name = " ".join(w for w in port.replace("(", " ").replace(")", " ").split() if not w.isdigit())[:40]
        if app.inp is not None and (port == app.dev_name or any(x.port == port for x in app.extras)):
            pass                                   # 이미 열려 있는 포트는 앱이 받아서 넘겨준다
        else:
            try:
                self.inp = app.midi_call(app.ui.mido.open_input, port, callback=lambda m: self.q.put(m))
            except Exception:
                self.say(tr("이 컨트롤러를 열지 못했습니다. 다른 프로그램이 쓰고 있으면 끄십시오", "Could not open this controller. Close any other app that is using it"))
                return
        app.tap = lambda p, m: self.q.put(m) if p == port else None          # 배우는 동안 믹서는 움직이지 않는다
        self.learn, self.port = surface.Learner(name, key), port
        self.prof, self.saved = self.learn.profile(), False
        self.drop_entry("name")
        self.note = ""
        self.draw()

    def stop_learn(self):
        self.app.tap = None
        if self.inp is not None:
            try:
                self.app.midi_call(self.inp.close)
            except Exception:
                pass
        self.inp = self.learn = self.port = None

    def close(self):
        self.stop_learn()
        super().close()

    def poll(self):
        if not self.alive:
            return
        got = changed = False
        while True:
            try:
                m = self.q.get_nowait()
            except queue.Empty:
                break
            if self.learn:
                got = True
                said = self.learn.message
                if self.learn.feed(m) or self.learn.message != said:
                    changed = True
        if changed:
            keep = {k: getattr(self.prof, k) for k in ("pickup", "lights", "motor", "toggle", "layout")}
            n = self.prof.strips
            self.prof = self.learn.profile(name=self.value("name") if "name" in self.boxes else self.learn.name)
            for k, v in keep.items():
                if k != "layout" or n == self.prof.strips and n:
                    setattr(self.prof, k, v)
            self.draw()
        elif got:
            self.draw_live()
        if time.monotonic() - self.ports_t > 3 and not self.learn:            # 꽂고 뽑는 것을 따라감
            old = self.ports
            self.scan_ports()
            if self.ports != old:
                self.draw()
        self.top.after(33, self.poll)

    def say(self, s):
        self.note = s
        self.draw()

    # --- 저장
    def rename(self, s):
        self.prof.name = s.strip()

    def save(self):
        app, p = self.app, self.prof
        p.name = (self.value("name").strip() if "name" in self.boxes else p.name) or tr("내 컨트롤러", "My controller")
        if not p.count("fader"):
            self.say(tr("페이더를 먼저 등록하십시오", "Register the faders first"))
            return
        port = self.port
        p.fader_out = p.motor or p.fader_out and p.knob == "rel"
        p.reindex()
        p = app.store.put(p)
        app.store.off.discard(p.id)
        app.store.save()
        self.stop_learn()
        self.pick(p, draw=False)
        now = app.dev.get()
        if app.inp is None and port and (now == str(self.ui.BT_LABEL) or now not in self.ports) and not any("smc" in n.lower() for n in self.ports):
            app.refresh_devices(prefer=port)          # 다른 컨트롤러가 없으면 이것을 바로 고른다
        app.use_profiles()
        self.say(tr("저장했습니다. 이제 이 컨트롤러를 꽂으면 이 설정으로 씁니다", "Saved. This controller will use these settings from now on"))

    def use_preset(self, p):
        """미리 만든 설정을 내 목록에 넣는다"""
        q = p.copy(id="", preset=False)
        q.note = p.note
        self.app.store.put(q)
        self.pick(q, draw=False)
        self.app.use_profiles()
        self.say(tr(*p.note) if p.note else tr("내 목록에 넣었습니다. 꽂으면 이 설정으로 씁니다", "Added. It is used when you plug the controller in"))

    def remove(self):
        self.app.store.remove(self.prof.id)
        self.pick(surface.PRESET["smc-mixer"])
        self.app.use_profiles()

    def turn(self):
        """함께 쓰기 켜고 끄기"""
        st = self.app.store
        st.off ^= {self.prof.id}
        st.save()
        self.app.use_profiles()
        self.draw()

    def export(self):
        name = "".join(c if c.isalnum() or c in "-_ " else "-" for c in self.prof.name).strip() or "controller"
        path = filedialog.asksaveasfilename(parent=self.top, defaultextension=".json", initialfile=f"GoMix-{name}.json", filetypes=[("GoMix", "*.json")])
        if path:
            try:
                self.app.store.export(self.prof, path)
                self.say(tr("파일로 내보냈습니다", "Exported"))
            except OSError as e:
                self.say(tr(f"내보내지 못했습니다: {e.strerror}", f"Could not export: {e.strerror}"))

    def load(self):
        path = filedialog.askopenfilename(parent=self.top, filetypes=[("GoMix", "*.json")])
        if not path:
            return
        try:
            p = self.app.store.put(self.app.store.load(path))
        except (OSError, ValueError, TypeError, KeyError):
            self.say(tr("GoMix 컨트롤러 파일이 아닙니다", "This is not a GoMix controller file"))
            return
        self.pick(p, draw=False)
        self.app.use_profiles()
        self.say(tr("불러왔습니다", "Loaded"))

    def edit(self, **kw):
        """고친 것을 바로 반영 (등록 중이거나 미리 만든 설정이면 저장할 때)"""
        for k, v in kw.items():
            setattr(self.prof, k, v)
        if "motor" in kw:
            self.prof.fader_out = self.prof.motor
        if self.saved and not self.learn:
            self.app.store.put(self.prof)
            self.app.use_profiles()
        self.draw()

    def set_place(self, strips, place):
        lay = list(self.prof.layout)
        for i in strips:
            lay[i] = place
        self.edit(layout=lay)

    def ask_place(self, strips):
        if self.prof.preset:
            self.say(tr("'쓰기'를 눌러 내 목록에 넣으면 바꿀 수 있습니다", "Press 'Use' to add it to your list, then you can change it"))
            return
        self.menu([(tr(*surface.PLACES[p]), lambda p=p: self.set_place(strips, p)) for p in ("bank", "aux", "fx", "lr", "none")])

    # --- 그리기
    def draw(self):
        if not self.alive:
            return
        self.frame(("여러 대를 등록하고 함께 씁니다", "Register several and use them together"))
        self.draw_list()
        self.line(330, 76, 330, self.H)
        self.draw_center()
        self.line(1104, 76, 1104, self.H)
        self.draw_right()

    def draw_list(self):
        C, x, y, w = self.C, 22, 98, 286
        items = [p for p in [surface.PRESET["smc-mixer"]] + self.app.store.items]
        rows = [(p, False) for p in items] + ([(self.prof, True)] if self.learn else [])
        big = 78 if len(rows) <= 4 else 58
        room = 7 if len(rows) > 4 else 4
        for p, now in rows[-room:] if len(rows) > room else rows:
            sel = now or not self.learn and p.id == self.prof.id
            lab, col = (tr("등록 중", "Learning"), "amber") if now else self.state(p)
            self.rr(x, y, w, big, 12, "#14232a" if sel else C["card"], C["accent2"] if sel else C["line"])
            n = min(10, max(1, p.strips))
            for i in range(n):
                gx, v = x + 18 + i * 42 / max(8, n), (.7, .5, .62, .3, .8, .45, .6, .72, .5, .66)[i]
                self.line(gx, y + big / 2 - 15, gx, y + big / 2 + 15, "#33506a" if sel else "#303747", 2)
                self.rr(gx - 2.6, y + big / 2 + 15 - v * 30 - 2.4, 5.2, 4.8, 1, C["accent"] if sel else "#c3c9d5" if col in ("green", "mint") else "#5f6779")
            t = self.text(x + w - 14, y + 16, lab, 12, C[col], anchor="e")
            self.dot(self.cv.bbox(t)[0] / self.k - 9, y + 16, 3.6, C[col])
            up = 12 if big > 60 else 4
            self.fit(self.text(x + 72, y + big / 2 - 11 + up / 2, p.name or "…", 15.5, bold=True), w - 86)
            self.text(x + 72, y + big / 2 + 11 + up / 2, p.summary() if p.strips else tr("페이더를 움직이십시오", "Move a fader"), 12.5, C["sub"])
            if not now:
                self.hit(x, y, w, big, lambda p=p: self.pick(p))
            y += big + 10
        self.button(x, y, w, 50, "+  " + tr("컨트롤러 등록", "Register a controller"), self.ask_port, fill=C["bg"], line="#3a4356", r=12)
        y += 78
        mine = {i.name for i in self.app.store.items}
        left = [p for p in surface.PRESETS if p.id != "smc-mixer" and p.name not in mine]
        if left and y < 820:
            self.text(x, y, tr("미리 만든 설정", "Ready-made profiles"), 13, C["sub"], True)
            y += 18
            for p in left:
                if y > 850:
                    break
                sel = not self.learn and self.prof.preset and p.id == self.prof.id
                self.rr(x, y, w, 38, 9, "#14232a" if sel else C["field"], C["accent2"] if sel else C["line"])
                name = tr("매키 방식 (X-Touch 등)", "Mackie mode (X-Touch…)") if p.id == "mackie" else p.name
                self.text(x + 14, y + 19, name, 13.5)
                self.hit(x, y, w - 60, 38, lambda p=p: self.pick(p))
                self.text(x + w - 14, y + 19, tr("쓰기", "Use"), 13, C["accent"], True, "e")
                self.hit(x + w - 60, y, 60, 38, lambda p=p: self.use_preset(p))
                y += 44

    ASK = {("fader", 0): (("맨 왼쪽 페이더를 끝까지 움직이십시오", "Move the leftmost fader all the way"),
                          ("맨 왼쪽과 맨 오른쪽만 움직이면 사이는 자동으로 채웁니다", "Only the first and last are needed. The rest are filled in")),
           ("fader", 1): (("이제 맨 오른쪽 페이더를 끝까지 움직이십시오", "Now move the rightmost fader all the way"), ("페이더가 몇 개인지도 함께 알아냅니다", "This also tells how many faders there are")),
           ("mute", 0): (("맨 왼쪽 뮤트 버튼을 누르십시오", "Press the leftmost mute button"), ("M이라고 적힌 줄입니다. 없으면 건너뛰십시오", "Usually marked M. Skip if there is none")),
           ("mute", 1): (("맨 오른쪽 뮤트 버튼을 누르십시오", "Press the rightmost mute button"), ("", "")),
           ("solo", 0): (("맨 왼쪽 솔로 버튼을 누르십시오", "Press the leftmost solo button"), ("S라고 적힌 줄입니다. 없으면 건너뛰십시오", "Usually marked S. Skip if there is none")),
           ("solo", 1): (("맨 오른쪽 솔로 버튼을 누르십시오", "Press the rightmost solo button"), ("", "")),
           ("fx", 0): (("리버브로 쓸 줄의 맨 왼쪽 버튼을 누르십시오", "Press the leftmost button of the reverb row"), ("R이라고 적힌 줄이 많습니다. 없으면 건너뛰십시오", "Often marked R. Skip if there is none")),
           ("fx", 1): (("같은 줄의 맨 오른쪽 버튼을 누르십시오", "Press the rightmost button of that row"), ("", "")),
           ("knob", 0): (("맨 왼쪽 노브를 오른쪽으로 끝까지 돌리십시오", "Turn the leftmost knob clockwise, all the way"), ("게인을 조절할 노브입니다. 없으면 건너뛰십시오", "This knob sets the gain. Skip if there is none")),
           ("knob", 1): (("맨 오른쪽 노브를 오른쪽으로 끝까지 돌리십시오", "Turn the rightmost knob clockwise, all the way"), ("", ""))}

    def draw_center(self):
        C, L, p, x, w = self.C, self.learn, self.prof, 356, 724
        singles = bool(L and L.step is None)
        if L and not singles:
            head, sub = self.ASK[(L.step, L.side)]
            head, sub = tr(*head), L.message or tr(*sub)
            col = C["amber"] if L.message else C["sub"]
        elif singles:
            job = L.single
            head = tr(f"'{tr(*surface.SINGLE_NAMES[job])}'에 쓸 버튼을 누르십시오", f"Press the button for '{tr(*surface.SINGLE_NAMES[job])}'") if job else tr("더 쓸 버튼이 있으면 골라 누르십시오", "Add more buttons if you like")
            sub, col = L.message or tr("다 됐으면 오른쪽 아래 '저장하고 쓰기'를 누르십시오", "When you are done, press 'Save and use'"), C["amber"] if L.message else C["sub"]
        else:
            head, sub, col = p.name, self.note or (tr(*p.note) if p.note else p.summary()), C["accent"] if self.note else C["sub"]
        self.fit(self.text(x, 117, head, 27, bold=True), w)
        self.fit(self.text(x, 149, self.note if L and self.note else sub, 15, col), w)
        # 단계
        sx = x
        for i, n in enumerate(("fader", "mute", "solo", "fx", "knob", None)):
            on = bool(L) and L.step == n
            done = bool(p.count(n)) if n else any(j in p.map for j in surface.SINGLES)
            label = tr(*surface.ROW_NAMES[n]) if n else tr("버튼", "Buttons")
            t = self.text(sx + 34, 194, label, 14, C["text"] if on or done else C["sub"], on, tag="step")
            ww = self.right(t) - sx + 14
            self.rr(sx, 178, ww, 32, 16, "#2a2210" if on else C["card"], C["amber"] if on else C["line"])
            self.dot(sx + 18, 194, 8.5, C["amber"] if on else C["accent2"] if done else "#2a303c")
            self.text(sx + 18, 194, str(i + 1), 11.5, "#2b1d00" if on else "#ffffff" if done else C["sub"], True, "center")
            self.cv.tag_raise(t)
            if L:
                self.hit(sx, 178, ww, 32, lambda n=n: self.go_step(n))
            sx += ww + 8
        if L and L.step:
            t = self.text(x + w, 194, tr("없는 것은 건너뛰기", "Skip this row"), 13.5, C["accent"], anchor="e")
            self.hit(self.cv.bbox(t)[0] / self.k - 8, 178, w, 32, self.skip)
        elif not L and self.saved:
            t = self.text(x + w, 194, tr("다시 배우기", "Learn again"), 13.5, C["accent"], anchor="e")
            self.hit(self.cv.bbox(t)[0] / self.k - 8, 178, w, 32, self.relearn)
        self.rr(x, 230, w, 494, 16, "#14171e", C["line"])
        self.draw_singles() if singles else self.draw_strips()
        # 들어오는 신호
        self.rr(x, 742, w, 118, 14, C["field"], C["line"])
        self.text(x + 20, 768, tr("들어오는 신호", "Incoming signal"), 13, C["sub"], True)
        self.draw_live()

    def go_step(self, n):
        if n is None:
            self.learn.step = None
            self.learn.reset()
        else:
            self.learn.begin(n)
            self.learned()
        self.draw()

    def learned(self):
        """배운 것이 바뀐 뒤 화면의 설정을 맞춤"""
        self.prof.map = dict(self.learn.map)
        self.prof.reindex()

    def skip(self):
        self.learn.skip()
        self.draw()

    def relearn(self):
        port = self.plugged(self.prof)
        if not port:
            self.say(tr("이 컨트롤러가 보이지 않습니다. USB로 꽂고 다시 누르십시오", "This controller is not connected. Plug it in and try again"))
            return
        old = self.prof
        self.start_learn(port)
        if self.learn:
            self.learn.name = old.name
            for k in ("id", "name", "pickup", "lights", "motor", "toggle"):
                setattr(self.prof, k, getattr(old, k))
            self.old_id = old.id
            self.draw()

    def shown(self):
        """그릴 줄 수: 맨 오른쪽을 배우기 전에는 몇 개인지 모르니 8개로"""
        n = self.prof.strips
        return max(n, 1) if n > 1 or not self.learn else 8

    def draw_strips(self):
        C, L, p, x0, w = self.C, self.learn, self.prof, 372, 692
        n = self.shown()
        sw = w / n
        slim = sw < 60
        for i in range(n):
            a, m = x0 + i * sw, x0 + (i + .5) * sw
            now = bool(L) and bool(L.step) and (i == 0 and L.side == 0 or i == n - 1 and L.side == 1)
            place = p.layout[i] if i < len(p.layout) and p.count("fader") > 1 else None
            col = C[self.PLACE_COL.get(place, "dim")]
            self.rr(a + 3, 244, sw - 6, 466, 11, "#241d0d" if now else "#171b23", C["amber"] if now else "#222835", 2 if now else 1)
            self.text(m, 265, str(i + 1), 14, C["amber"] if now else C["sub"], True, "center")

            def tone(row, job):
                """(칠, 테두리, 글자색)"""
                if now and L.step == row:
                    return "#3a2c0c", C["amber"], C["amber"]
                return ("#1d3a38", None, C["mint"]) if job in p.map else ("#12151b", "#2b3240", "#4a5262")
            f, o, ink = tone("knob", f"knob.{i}")
            r = min(16, sw * .24)
            self.dot(m, 300, r, f, o or "#2f6660")
            if f"knob.{i}" in p.map:
                self.line(m, 300, m + r * .62, 300 - r * .62, ink, 2)
            bw = min(44, sw - 16)
            for q, (row, lab) in enumerate((("solo", "S"), ("mute", "M"), ("fx", "R"))):
                f, o, ink = tone(row, f"{row}.{i}")
                self.rr(m - bw / 2, 332 + q * 31, bw, 24, 6, f, o)
                self.text(m, 344 + q * 31, lab, 12, ink, True, "center")
            f, o, ink = tone("fader", f"fader.{i}")
            have = f"fader.{i}" in p.map
            if now and L.step == "fader" and L.live and L.live[0].startswith(("cc", "pb")):
                pass                                          # 움직이는 손잡이는 draw_live가 그린다
            elif have:
                self.fader(m, 450, 650, (.72, .5, .62, .36, .8, .46, .6, .7)[i % 8], col if place else C["accent"], w=min(42, sw - 14), h=24)
            else:
                self.rr(m - 3.5, 450, 7, 200, 3.5, "#07090c", "#232937")
                self.rr(m - min(42, sw - 14) / 2, 540, min(42, sw - 14), 24, 5, "#12151b", C["amber"] if now and L.step == "fader" else "#3a4356")
            if have:
                self.text(m, 676, surface.src_label(p.map[f"fader.{i}"]), 11 if slim else 12, C["sub"], anchor="center")
            if place:
                self.text(m, 695, {"bank": tr("뱅크", "Bank"), "aux": "AUX", "fx": "FX1", "lr": tr("메인", "Main"), "none": "—"}[place], 11.5, col, True, "center")
                self.hit(a, 440, sw, 270, lambda i=i: self.ask_place([i]))

    def draw_singles(self):
        C, L, x0 = self.C, self.learn, 372
        for i, job in enumerate(surface.SINGLES):
            x, y = x0 + i % 3 * 231, 250 + i // 3 * 116
            now, have = L.single == job, job in self.prof.map
            self.rr(x, y, 219, 102, 12, "#241d0d" if now else "#171b23", C["amber"] if now else C["line"], 2 if now else 1)
            self.text(x + 18, y + 34, tr(*surface.SINGLE_NAMES[job]), 15, bold=True)
            self.text(x + 18, y + 66, tr("버튼을 누르십시오", "Press a button") if now else surface.src_label(self.prof.map[job]) if have else tr("비어 있음", "Not set"), 13,
                      C["amber"] if now else C["mint"] if have else C["dim"])
            self.hit(x, y, 219, 102, lambda job=job: self.ask_single(job))

    def ask_single(self, job):
        self.learn.begin_single(job)
        self.learned()
        self.draw()

    def draw_live(self):
        """신호가 들어올 때마다 바뀌는 부분만"""
        C, L, x, w = self.C, self.learn, 356, 724
        self.cv.delete("live")
        if not L or not L.live:
            self.text(x + 20, 806, tr("컨트롤러를 만지면 여기에 보입니다", "Touch the controller to see it here") if L else tr("등록 중에 만진 신호가 여기에 보입니다", "Signals show here while you register"), 15, C["dim"], tag="live")
            return
        src, v = L.live
        self.text(x + 20, 802, surface.src_label(src), 25, C["amber"], True, tag="live")
        self.text(x + 20, 836, tr(f"채널 {int(src.split(':')[1]) + 1} · 값 {round(v)}", f"Channel {int(src.split(':')[1]) + 1} · value {round(v)}"), 14, tag="live")
        gx0, gx1, top, bot = x + 190, x + w - 24, 762, 840
        for q in (0, .5, 1):
            self.line(gx0, bot - q * (bot - top), gx1, bot - q * (bot - top), "#1c212c", tag="live")
        tr_ = L.trace
        pts = [(gx1 - (len(tr_) - 1 - i) * (gx1 - gx0) / 159, bot - t / 127 * (bot - top)) for i, t in enumerate(tr_)]
        if len(pts) > 1:
            self.cv.create_line([self.px(c) for pt in pts for c in pt], fill=C["amber"], width=2.4, smooth=True, capstyle="round", joinstyle="round", tags="live")
        self.dot(*pts[-1], 5, C["amber"], tag="live")
        if L.step == "fader" and src.startswith(("cc", "pb")):
            n = self.shown()
            sw = 692 / n
            i = 0 if L.side == 0 else n - 1
            self.fader(372 + (i + .5) * sw, 450, 650, v / 127, C["amber"], "#ffe3ab", w=min(42, sw - 14), h=26, tag="live")

    def draw_right(self):
        C, p, x, w = self.C, self.prof, 1126, 292
        locked = p.preset
        self.text(x, 112, tr("컨트롤러 이름", "Controller name"), 13, C["sub"])
        if locked:
            self.rr(x, 126, w, 44, 10, C["bg"], C["line"])
            self.text(x + 14, 148, p.name, 16, C["sub"])
        else:
            self.entry("name", x, 126, w, p.name, self.rename)
        self.text(x, 200, tr("페이더가 맡을 자리", "What each fader does"), 13, C["sub"])
        groups = []
        for i, pl in enumerate(p.layout):
            if groups and groups[-1][0] == pl:
                groups[-1][1].append(i)
            else:
                groups.append((pl, [i]))
        y = 214
        if p.count("fader") > 1:
            groups = groups[:6]
            self.rr(x, y, w, len(groups) * 42, 10, C["card"], C["line"])
            for q, (pl, idx) in enumerate(groups):
                yy = y + q * 42
                if q:
                    self.line(x + 14, yy, x + w - 14, yy)
                self.rr(x + 14, yy + 14, 4, 14, 2, C[self.PLACE_COL[pl]])
                self.text(x + 28, yy + 21, f"{idx[0] + 1} – {idx[-1] + 1}" if len(idx) > 1 else str(idx[0] + 1), 14.5, bold=True)
                self.text(x + w - 36, yy + 21, tr(*surface.PLACES[pl]), 14.5, anchor="e")
                self.line(x + w - 25, yy + 19, x + w - 20.5, yy + 24, C["sub"], 1.6)
                self.line(x + w - 20.5, yy + 24, x + w - 16, yy + 19, C["sub"], 1.6)
                self.hit(x, yy, w, 42, lambda idx=idx: self.ask_place(idx))
            y += len(groups) * 42
        else:
            self.rr(x, y, w, 42, 10, C["card"], C["line"])
            self.text(x + 14, y + 21, tr("페이더를 등록하면 정해집니다", "Set once the faders are registered"), 13, C["dim"])
            y += 42
        y += 30
        rows = [("motor", tr("모터 페이더", "Motor faders"), tr("페이더가 스스로 움직입니다", "Faders move by themselves")),
                ("lights", tr("버튼 불 돌려주기", "Button lights"), tr("믹서에서 바꿔도 불이 맞습니다", "Lights follow the mixer")),
                ("toggle", tr("버튼이 한 번 걸러 먹힘", "Buttons work every other press"), tr("그럴 때만 켜십시오", "Turn on only if that happens"))]
        if not p.motor:
            rows.insert(0, ("pickup", tr("페이더 튐 방지", "Jump prevention"), tr("실제 값을 지날 때부터 따라갑니다", "Follows once it meets the real level")))
        for key, name, desc in rows:
            if y > 640:
                break
            self.text(x, y + 3, name, 15, bold=True)
            self.text(x, y + 24, desc, 12.5, C["sub"])
            on = getattr(p, key)
            self.toggle(x + w - 42, y, on, (lambda: self.ask_place([])) if locked else (lambda key=key, on=on: self.edit(**{key: not on})))
            y += 56
        if locked and p.id != "smc-mixer":
            self.button(x, 766, w, 50, tr("쓰기", "Use"), lambda: self.use_preset(surface.PRESET[p.id]), C["accent"], C["accent_ink"], 16, 12)
        elif self.learn or not self.saved and not locked:
            ok = p.count("fader") > 1
            self.button(x, 766, w, 50, tr("저장하고 쓰기", "Save and use"), self.save, C["accent"] if ok else "#2a2f3a", C["accent_ink"] if ok else C["sub"], 16, 12)
            self.button(x, 826, w, 42, tr("그만두기", "Cancel"), lambda: self.pick(surface.PRESET["smc-mixer"]), C["bg"], C["sub"], 14, 12, C["line"], False)
        elif not locked:
            off = p.id in self.app.store.off
            self.button(x, 766, w, 50, tr("다시 쓰기", "Use again") if off else tr("이 컨트롤러 쉬게 하기", "Stop using this one"), self.turn, C["accent"] if off else "#262c38",
                        C["accent_ink"] if off else C["text"], 15, 12)
            self.button(x, 826, w / 2 - 5, 42, tr("파일로 내보내기", "Export"), self.export, C["bg"], C["sub"], 13.5, 12, C["line"], False)
            self.button(x + w / 2 + 5, 826, w / 2 - 5, 42, tr("목록에서 빼기", "Remove"), self.remove, C["bg"], C["sub"], 13.5, 12, C["line"], False)


# ================================================================ 믹서 고르기
class Mixers(Pane):
    TITLE = ("믹서", "Mixer")
    CAPS = (("fader", ("페이더", "Fader")), ("mute", ("뮤트", "Mute")), ("gain", ("게인", "Gain")), ("solo", ("솔로", "Solo")), ("fx", ("리버브", "Reverb")))
    AUTO = mixers.Card("auto", "Behringer · Midas", "자동", "XR18 · MR18 · X32", 32, state="has")

    def __init__(self, app):
        super().__init__(app)
        self.sel = app.mixer_kind.get()
        self.found, self.busy, self.note = None, False, ""
        self.done = queue.Queue()
        self.poll()

    def poll(self):
        if not self.alive:
            return
        try:
            self.found = self.done.get_nowait()
            self.busy = False
            self.note = "" if self.found else tr("찾지 못했습니다. 믹서와 같은 네트워크인지 확인하거나 IP를 직접 넣으십시오", "Nothing found. Check that you are on the mixer's network, or type its IP")
            self.draw()
        except queue.Empty:
            pass
        self.top.after(120, self.poll)

    def card(self, kind):
        return self.AUTO if kind == "auto" else mixers.CARD[kind]

    def choose(self, kind):
        self.sel, self.note = kind, ""
        self.draw()

    def search(self):
        """같은 네트워크에서 믹서를 찾는다 (예전 기종은 앱의 찾기, 새 기종은 scan)"""
        if self.busy:
            return
        if self.app.inp is not None:
            self.note = tr("연동 중에는 찾지 않습니다. 먼저 연동을 중지하십시오", "Stop the link first, then search")
            self.draw()
            return
        self.busy, self.found, self.note = True, None, ""
        self.draw()

        def run():
            out = []
            try:
                out += list(self.ui.find_x18())
            except Exception:
                pass
            try:
                out += mixers.scan(self.local_ips())
            except Exception as e:
                print(tr(f"(믹서 찾기 실패: {e})", f"(Mixer search failed: {e})"))
            self.done.put(out)
        threading.Thread(target=run, daemon=True).start()

    def local_ips(self):
        import socket
        f = getattr(self.ui, "local_ifaces", None)
        if f:
            return [i[1] for i in f()]
        try:
            return [i for i in socket.gethostbyname_ex(socket.gethostname())[2] if not i.startswith("127.")]
        except OSError:
            return []

    def take(self, m):
        ip, name, model, kind = m
        self.drop_entry("ip")
        self.ip0 = ip

        def go(k):
            self.found = None
            self.choose(k)
        if kind == "sq":
            self.menu([(tr("어느 기종입니까?", "Which one is it?"), None)] + [(self.card(k).name, lambda k=k: go(k)) for k in ("sq", "cq", "qu5")])
        else:
            go(kind)

    def apply(self):
        app = self.app
        if app.inp is not None and self.sel != app.mixer_kind.get():
            self.note = tr("연동 중에는 바꿀 수 없습니다. 먼저 연동을 중지하십시오", "Stop the link first, then change the mixer")
            self.draw()
            return
        ip = self.value("ip").strip()
        if ip and app.inp is None:
            app.set_ip(ip)
        app.mixer_kind.set(self.sel)
        app.set_mixer_kind()
        self.close()

    def draw(self):
        if not self.alive:
            return
        C = self.C
        self.frame(("연결할 믹서를 고릅니다", "Pick the mixer you are using"))
        x, y = 26, 98
        self.rr(x, y, 420, 44, 11, C["field"], C["line"])
        self.dot(x + 22, y + 20, 6.5, None, C["sub"], 1.8)
        self.line(x + 27, y + 25, x + 32, y + 30, C["sub"], 2)
        q = self.entry("q", x + 30, y, 390, "", lambda s: self.top.after_idle(self.draw), 15, hide=True)
        if not q.get() and self.top.focus_get() is not q:
            self.text(x + 44, y + 22, tr("이름이나 번호로 찾기", "Search by name or number"), 15, C["dim"])
            self.hit(x, y, 420, 44, self.type_name)
        self.button(x + 434, y, 206, 44, tr("찾는 중…", "Searching…") if self.busy else tr("네트워크에서 찾기", "Search the network"), self.search)
        if self.note:
            self.text(x + 656, y + 22, self.note, 13, C["amber"], width=330)
        self.draw_found() if self.found else self.draw_cards()
        self.line(1052, 76, 1052, self.H)
        self.draw_right()

    def type_name(self):
        q = self.boxes["q"][0]
        q.bind("<FocusOut>", lambda e: self.top.after_idle(self.draw))
        self.cv.create_window(self.px(70), self.px(120), window=q, anchor="w", width=self.px(362), tags="all_")
        q.focus_force()
        self.top.after(30, self.draw)

    def draw_found(self):
        C, x, y = self.C, 26, 160
        self.text(x, y + 14, tr("찾은 믹서", "Mixers found"), 17, bold=True)
        t = self.text(1002, y + 14, tr("모든 믹서 보기", "Show all mixers"), 14, C["accent"], anchor="e")
        self.hit(self.cv.bbox(t)[0] / self.k - 8, y - 4, 140, 34, lambda: (setattr(self, "found", None), self.draw()))
        for i, m in enumerate(self.found[:8]):
            yy = y + 44 + i * 78
            self.rr(x, yy, 978, 66, 12, C["card"], C["line"])
            self.text(x + 22, yy + 25, m[2] if m[3] != "sq" else tr("Allen & Heath 믹서 (SQ · CQ · Qu-5/6/7)", "Allen & Heath mixer (SQ · CQ · Qu-5/6/7)"), 17, bold=True)
            self.text(x + 22, yy + 47, "  ·  ".join(v for v in (m[1], m[0]) if v), 13, C["sub"])
            self.text(x + 956, yy + 33, tr("고르기", "Pick"), 14, C["accent"], True, "e")
            self.hit(x, yy, 978, 66, lambda m=m: self.take(m))

    def draw_cards(self):
        C, q = self.C, self.value("q").lower().replace(" ", "").replace("-", "")
        cards = [c for c in [self.card(k) for k in ("qu", "sq", "wing", "xair", "x32", "qu5", "cq", "auto")]
                 if not q or q in (c.maker + c.name + c.models).lower().replace(" ", "").replace("-", "") or any(q in (c.name + n).lower().replace(" ", "").replace("-", "") for n in c.models.split(" · "))]
        gw, gh = 322, 212
        for i, c in enumerate(cards):
            a, b = 26 + i % 3 * (gw + 14), 160 + i // 3 * (gh + 14)
            sel = c.kind == self.sel
            self.rr(a, b, gw, gh, 14, "#14232a" if sel else C["card"], C["accent"] if sel else C["line"], 2 if sel else 1)
            self.text(a + 18, b + 23, c.maker, 12.5, C["sub"])
            self.text(a + 18, b + 50, tr("자동", "Auto") if c.kind == "auto" else c.name, 24, bold=True)
            self.text(a + 18, b + 75, c.models, 13.5, C["sub"])
            if c.kind == "auto":
                self.text(a + 18, b + 128, tr("답하는 믹서에 맞춰 스스로 고릅니다", "Picks whichever of these answers"), 13.5, C["sub"], width=gw - 36)
            else:
                st, bw = (gw - 36) / 48, 0
                for z in range(48):                     # 채널 수만큼 선 눈금 = 이 믹서의 크기
                    on = z < c.channels
                    h = (26 if z % 8 == 0 else 17) if on else 3
                    self.cv.create_rectangle(self.px(a + 18 + z * st), self.px(b + 137 - h), self.px(a + 18 + z * st) + max(2, self.px(st * .5)), self.px(b + 137), outline="",
                                             fill=(C["accent"] if sel else "#5b8f8b") if on else "#262b36", tags="all_")
                self.text(a + 18, b + 153, tr(f"{c.channels}채널", f"{c.channels} channels"), 12.5, C["sub"])
            px = a + 18
            for cap, name in self.CAPS:
                have = c.kind == "auto" or cap in ("fader", "mute") or c.model.has(cap)
                t = self.text(px + 7, b + 182, tr(*name), 12, (C["mint"] if sel else "#c3c9d5") if have else "#596175")
                ww = self.right(t) - px + 7
                self.rr(px, b + 170, ww, 24, 6, ("#1d3a38" if sel else "#222835") if have else None, None if have else "#2b3240")
                self.cv.tag_raise(t)
                if not have:
                    self.line(px + 6, b + 182, px + ww - 6, b + 182, "#596175")
                px += ww + 5.5
            self.hit(a, b, gw, gh, lambda c=c: self.choose(c.kind))
        if not cards:
            self.text(26, 190, tr("맞는 믹서가 없습니다. 아직 붙이지 못한 기종일 수 있습니다", "No match. That mixer may not be supported yet"), 15, C["sub"])

    def draw_right(self):
        C, x, w, c = self.C, 1076, 340, self.card(self.sel)
        self.text(x, 115, tr("자동", "Auto") if c.kind == "auto" else c.name, 30, bold=True)
        self.text(x, 148, c.maker + tr(" · 랜이나 와이파이로 연결", " · over the network"), 14, C["sub"])
        self.text(x, 179, tr("믹서 IP", "Mixer IP"), 13, C["sub"])
        self.entry("ip", x, 192, w, getattr(self, "ip0", None) or self.app.ip.get())
        y = 254
        if c.note:
            self.rr(x, y, w, 66, 10, "#231c0d", "#5b4310")
            self.dot(x + 21, y + 24, 8, None, C["amber"], 1.6)
            self.text(x + 21, y + 24, "!", 12, C["amber"], True, "center")
            self.text(x + 38, y + 24, tr(*c.note[:2]), 14, "#ffd98a", True)
            self.text(x + 38, y + 46, tr(*c.note[2:]), 12.5, "#cdb27a")
            y += 82
        if c.kind != "auto":
            self.text(x, y + 8, tr("제조사 문서를 보고 만들었고, 실제 장비로는 확인하지 못했습니다", "Built from the maker's document. Not yet checked on the real mixer") if c.link else
                      tr("공개된 문서를 보고 만들었고, 실제 장비로는 확인하지 못했습니다", "Built from public documents. Not yet checked on the real mixer"), 12.5, C["dim"], width=w)
            y += 36
        self.text(x, y + 10, tr("화면이 믹서에 맞춰 바뀝니다", "The view fits the mixer"), 16, bold=True)
        self.text(x, y + 32, tr("없는 기능은 칸째로 사라집니다", "Missing functions are left out"), 13, C["sub"])
        y += 50
        me = "xair" if c.kind == "auto" else c.kind
        trio = [me] + [k for k in ("qu", "sq", "wing") if k != me][:2]
        h, cw = self.H - 84 - y, (w - 20) / 3
        for i, k in enumerate(trio):
            m, a = mixers.MODELS[k], x + i * (cw + 10)
            mid, sel = a + cw / 2, i == 0
            self.rr(a, y, cw, h, 11, "#14232a" if sel else "#14171e", C["accent2"] if sel else C["line"])
            self.rr(a + 8, y + 9, cw - 16, 25, 6, C["accent"] if sel else "#232836")
            self.fit(self.text(mid, y + 21.5, mixers.CARD[k].name.split(" · ")[0], 13, C["accent_ink"] if sel else C["sub"], True, "center"), cw - 20)
            z = y + 46
            if m.has("gain"):
                self.knob(mid, z + 20, 15, .52, "#7cc8ff")
                self.text(mid, z + 52, f"{m.gain_db(.52):+.1f}", 12, "#7cc8ff", True, "center")
                z += 68
            if m.has("solo"):
                self.rr(a + 10, z, cw - 20, 24, 6, "#212632", "#2b3140")
                self.text(mid, z + 12, "S", 12, C["dim"], True, "center")
                z += 30
            self.rr(a + 10, z, cw - 20, 24, 6, C["orange"])
            self.text(mid, z + 12, "FX", 12, "#2b1500", True, "center")
            z += 44
            fb, v = y + h - 78, (.74, .6, .66)[i]
            self.fader(mid, z, fb, v, C["accent"], w=38, h=24)
            self.rr(a + 10, fb + 16, cw - 20, 24, 6, "#212632", "#2b3140")
            self.text(mid, fb + 28, "M", 12, C["dim"], True, "center")
            self.text(mid, y + h - 18, f"{mixers.v_to_db(v):+.1f}", 13, bold=True, anchor="center")
        self.button(x, self.H - 66, w, 46, tr("이 믹서로 정하기", "Use this mixer"), self.apply, C["accent"], C["accent_ink"], 16, 12)

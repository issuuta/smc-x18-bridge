# -*- coding: utf-8 -*-
"""GoMix 믹서 연결부 (윈도우용·맥용이 함께 쓴다)

앱 안에서는 어떤 믹서든 X AIR 식 주소와 0~1 값으로 다룬다. 믹서마다 다른 점은 여기서 옮긴다.
  /ch/NN/mix/fader·on   /ch/NN/mix/07/level(리버브 보내기)   /headamp/NN/gain   /-stat/solosw/NN
  /lr/mix/fader·on      /rtn/1/mix/fader·on(리버브 리턴)     /rtn/aux/mix/fader·on
새 믹서를 붙이려면: Model을 하나 만들고, CachedLink를 이어받아 connect · push · ask_value를 채운 뒤 KINDS에 넣는다.
실제 장비로 확인한 기종은 verified에 적는다 (지금은 없음 — 제조사 문서와 흉내 프로그램으로만 확인)."""
import socket
import threading
import time


def tr(ko, en):          # 앱이 켜질 때 앱의 tr로 바뀐다
    return ko


# ---------------------------------------------------------------- 페이더 곡선 (X AIR 0~1 ↔ dB)
def v_to_db(v):
    if v <= 0:
        return -144.0
    return v * 40 - 30 if v >= 0.5 else v * 80 - 50 if v >= 0.25 else v * 160 - 70 if v >= 0.0625 else v * 480 - 90


def db_to_v(db):
    if db <= -90:
        return 0.0
    v = (db + 30) / 40 if db >= -10 else (db + 50) / 80 if db >= -30 else (db + 70) / 160 if db >= -60 else (db + 90) / 480
    return min(1.0, max(0.0, v))


def interp(x, pts):
    """pts = [(x, y)…] 오름차순. 사이는 곧은 선으로"""
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


# ---------------------------------------------------------------- 기종
class Model:
    """믹서 기종마다 다른 점.
    caps: gain(게인) · solo(솔로) · fx(리버브 보내기와 리턴) · aux(AUX 자리) — 없는 것은 화면과 버튼에서 빠진다."""

    def __init__(self, kind, name, n, aux_gain=(), aux_solo=None, fx_solo=None, caps=("gain", "solo", "fx", "aux"),
                 gain=(-12.0, 60.0), aux_trim=False, aux_name="AUX", fx_name="FX1"):
        self.kind, self.name, self.n = kind, name, n
        self.banks = self.banks_of(5)
        self.aux_gain, self.aux_solo, self.fx_solo = tuple(aux_gain), aux_solo, fx_solo
        self.caps, self.gain, self.aux_trim = frozenset(caps), gain, aux_trim
        self.aux_name, self.fx_name = aux_name, fx_name

    def banks_of(self, k):
        """페이더 k개로 나눈 뱅크"""
        k = max(1, k)
        return [(a, min(a + k - 1, self.n)) for a in range(1, self.n + 1, k)]

    def has(self, cap):
        return cap in self.caps

    def first_shown(self, bank, banks=None, wide=16):
        """화면에 보일 16채널의 첫 번호: 지금 뱅크가 다 보이는 자리"""
        banks = banks or self.banks
        k = banks[0][1] - banks[0][0] + 1
        per = max(1, wide // k)
        return max(1, min(bank // per * per * k + 1, self.n - wide + 1))

    def gain_db(self, v):
        return self.gain[0] + v * (self.gain[1] - self.gain[0])

    def gain_step(self):
        return 0.5 / (self.gain[1] - self.gain[0])


XAIR = Model("xair", "XR18", 16, ("/headamp/17/gain", "/headamp/18/gain"), "17", "18")       # XR18·X18·MR18: AUX = 입력 17·18
X32 = Model("x32", "X32", 32, ("/rtn/aux/preamp/trim",), "33", "41", aux_trim=True)         # X32·M32: AUX = AUX IN 1·2 (디지털 트림)
QU = Model("qu", "Qu", 32, aux_solo="81", fx_solo="82", gain=(-5.0, 60.0), aux_name="ST1")
QU24 = Model("qu", "Qu-24", 24, aux_solo="81", fx_solo="82", gain=(-5.0, 60.0), aux_name="ST1")
QU16 = Model("qu", "Qu-16", 16, aux_solo="81", fx_solo="82", gain=(-5.0, 60.0), aux_name="ST1")
SQ = Model("sq", "SQ", 48, caps=("fx",))
QU5 = Model("qu5", "Qu-5/6/7", 32, caps=("fx", "aux"), aux_name="ST1")
CQ = Model("cq", "CQ", 16, caps=("fx", "aux"), aux_name="ST1")
WING = Model("wing", "WING", 40, ("/headamp/81/gain",), "81", "82", gain=(-3.0, 45.5), aux_name="AUX1")
MODELS = {"xair": XAIR, "x32": X32, "qu": QU, "sq": SQ, "qu5": QU5, "cq": CQ, "wing": WING}


# ---------------------------------------------------------------- 공통: 값을 기억하는 연결
class CachedLink:
    """믹서가 알려 준 값을 기억해 두고 바로 답하는 연결. 믹서에서 바뀐 값은 on_change(주소, 값)로 알린다."""
    model, PORT, NOTE = None, 0, None
    ECHO = 0.6           # 방금 내가 보낸 주소에 돌아오는 값은 이 시간 동안 무시 (손을 따라 되돌아오는 메아리)

    def __init__(self, ip, port=None):
        self.addr = (ip, port or self.PORT)
        self.cache, self.sent, self.late = {}, {}, {}
        self.cv = threading.Condition()
        self.on_change = None        # (주소, 값) — 믹서에서 바뀌었을 때
        self.on_state = None         # (연결됨?) — 끊김·다시 연결
        self.name, self.up, self.closed = "", False, False
        self.conn_lock = threading.Lock()

    # --- 믹서마다 채울 것
    def connect(self, timeout):      # 연결하고 상태를 읽는다 → 됐으면 True
        raise NotImplementedError

    def push(self, address, value):  # 믹서로 보낸다
        raise NotImplementedError

    def ask_value(self, address):    # 값을 물어본다 (답은 learn으로)
        pass

    # --- 앱이 쓰는 것 (OscLink와 같은 모양)
    def alive(self, timeout=0.6):
        with self.conn_lock:
            if self.up:
                return True
            if self.closed:
                return False
            try:
                self.up = bool(self.connect(max(timeout, 1.0)))
            except OSError:
                self.up = False
            if not self.up:
                self.drop()
            return self.up

    def model_name(self):
        return self.name or self.model.name

    def prepare(self):
        pass

    def shown(self, address):
        return address

    def query(self, address, timeout=0.3, index=0):
        with self.cv:
            if address in self.cache:
                return self.cache[address]
        if not self.up or not self.known(address):
            return None
        try:
            self.ask_value(address)
        except OSError:
            return None
        end = time.monotonic() + timeout
        with self.cv:
            while address not in self.cache:
                left = end - time.monotonic()
                if left <= 0:
                    return None
                self.cv.wait(left)
            return self.cache[address]

    def known(self, address):
        return True

    def send_message(self, address, value):
        if not self.known(address):
            return
        with self.cv:
            self.cache[address] = value
            self.sent[address] = time.monotonic()
            self.late.pop(address, None)
        if self.up:
            self.push(address, value)

    def learn(self, address, value, tol=0.004):
        """믹서가 알려 준 값"""
        with self.cv:
            old = self.cache.get(address)
            if time.monotonic() - self.sent.get(address, -9) < self.ECHO and old is not None:
                if not self.late:
                    threading.Timer(self.ECHO + 0.1, self.relearn).start()
                self.late[address] = (value, max(tol, 0.01) if tol else 0)       # 메아리인지 믹서에서 만진 것인지는 조금 뒤에 다시 본다
                return
            if old is not None and abs(old - value) <= tol:
                return                   # 같은 값(믹서의 눈금으로 깎인 차이)은 그대로 둔다
            self.cache[address] = value
            self.cv.notify_all()
        if old is not None and self.on_change:
            self.on_change(address, value)

    def relearn(self):
        with self.cv:
            late, self.late = self.late, {}
        if self.up:
            for a, (v, tol) in late.items():
                CachedLink.learn(self, a, v, tol)

    def drop(self):
        """연결을 놓는다"""

    def lost(self):
        """쓰는 중에 끊겼을 때: 알리고, 뒤에서 다시 연결한다"""
        if self.closed or not self.up:
            return
        self.up = False
        self.drop()
        if self.on_state:
            self.on_state(False)

        def again():
            while not self.closed and not self.up:
                time.sleep(2)
                with self.cv:
                    old, self.cache = self.cache, {}
                if self.closed:
                    return
                if not self.alive(1.5):
                    with self.cv:
                        self.cache = old
            if self.up and self.on_state:
                self.on_state(True)
        threading.Thread(target=again, daemon=True).start()

    def close(self):
        self.closed, self.up = True, False
        self.drop()


# ---------------------------------------------------------------- Allen & Heath: 랜으로 오가는 미디 (TCP 51325)
class MidiParser:
    """바이트 → ("note", 채널, 번호, 세기) · ("cc", 채널, 번호, 값) · ("sysex", bytes). 상태 바이트 생략(러닝 스테이터스)도 읽는다"""

    def __init__(self):
        self.status, self.data, self.sx = 0, [], None

    def feed(self, data):
        out = []
        for b in data:
            if b >= 0xF8:                    # 실시간 신호(활성 감지 FE 등)는 어디에나 끼어들 수 있다
                continue
            if b == 0xF0:
                self.sx, self.status = [], 0
            elif b == 0xF7:
                if self.sx is not None:
                    out.append(("sysex", bytes(self.sx)))
                self.sx = None
            elif b >= 0x80:
                self.sx, self.data = None, []
                self.status = b if b < 0xF0 else 0
            elif self.sx is not None:
                self.sx.append(b)
            elif self.status:
                self.data.append(b)
                kind = self.status & 0xF0
                need = 1 if kind in (0xC0, 0xD0) else 2
                if len(self.data) == need:
                    d, self.data = self.data, []
                    if kind == 0x90 or kind == 0x80:
                        out.append(("note", self.status & 15, d[0], d[1] if kind == 0x90 else 0))
                    elif kind == 0xB0:
                        out.append(("cc", self.status & 15, d[0], d[1]))
        return out


class MidiTcpLink(CachedLink):
    PORT = 51325
    QUIET = 12.0         # 이만큼 아무 소식이 없으면 끊긴 것으로 본다

    def __init__(self, ip, port=None):
        super().__init__(ip, port)
        self.sock, self.ch, self.wlock = None, 0, threading.Lock()
        self.heard = 0.0

    def open(self, timeout):
        s = socket.create_connection(self.addr, timeout=timeout)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        s.settimeout(1.0)
        self.sock, self.heard = s, time.monotonic()
        self.nr = {}
        threading.Thread(target=self.read, args=(s,), daemon=True).start()

    def read(self, s):
        p = MidiParser()
        while self.sock is s:
            try:
                data = s.recv(4096)
                if not data:
                    break
                self.heard = time.monotonic()
            except socket.timeout:
                data = b""
            except OSError:
                break
            for m in p.feed(data):
                try:
                    self.on_midi(m)
                except Exception as e:       # 모르는 신호 하나 때문에 연결이 멈추지 않게
                    print(tr(f"믹서 신호를 읽지 못함: {e}", f"Could not read a mixer message: {e}"))
            if self.up:
                self.tick()
                if time.monotonic() - self.heard > self.QUIET:
                    break
        if self.sock is s:
            self.lost()

    def tick(self):
        """1초쯤마다"""

    def raw(self, *b):
        s = self.sock
        if s is None:
            return
        try:
            with self.wlock:
                s.sendall(bytes(b))
        except OSError:
            self.lost()

    def drop(self):
        s, self.sock = self.sock, None
        if s:
            try:
                s.close()
            except OSError:
                pass

    def nrpn_in(self, ch, cc, v):
        """NRPN 네 조각을 모은다 → (99번 값, 98번 값, 6번 값, 38번 값) 또는 None"""
        st = self.nr.setdefault(ch, {})
        if cc in (99, 98, 6):
            st[cc] = v
        elif cc == 38 and 99 in st and 98 in st and 6 in st:
            return st[99], st[98], st.pop(6), v
        return None


QU_FADER = [(0, -144.0), (1, -88.0), (12, -45.0), (16, -40.0), (23, -35.0), (31, -30.0), (39, -25.0), (47, -20.0), (54, -15.0),
            (63, -10.0), (79, -5.0), (98, 0.0), (114, 5.0), (127, 10.0)]          # 문서의 표 (사이는 곧은 선)
QU_HEAD = (0x00, 0x00, 0x1A, 0x50, 0x11, 0x01, 0x00)
QU_BOX = {1: ("Qu-16", QU16), 2: ("Qu-24", QU24), 3: ("Qu-32", QU), 4: ("Qu-Pac", QU), 5: ("Qu-SB", QU)}


class QuLink(MidiTcpLink):
    """Qu-16·24·32·Pac·SB (펌웨어 1.9부터) — 제조사 문서 "Qu MIDI Protocol V1.9"
    AUX 자리 = ST1, 리버브 = FX1. 한 번에 프로그램 하나만 연결된다."""
    model = QU
    NOTE = ("한 번에 하나만 연결됩니다", "One connection at a time")

    def __init__(self, ip, port=None):
        super().__init__(ip, port)
        self.done = threading.Event()
        self.last_fe = 0.0

    @staticmethod
    def dst(address):
        """앱 주소 → (Qu 채널 번호, 종류)"""
        p = address.split("/")
        try:
            if p[1] == "ch":
                c = 0x20 + int(p[2]) - 1
                return (c, "send") if p[-1] == "level" else (c, {"fader": "fader", "on": "mute"}.get(p[-1]))
            if p[1] == "headamp":
                return 0x20 + int(p[2]) - 1, "gain"
            if p[1] == "-stat":
                c = {"81": 0x40, "82": 0x08}.get(p[3]) or 0x20 + int(p[3]) - 1
                return c, "solo"
            c = {"lr": 0x67, "rtn/1": 0x08, "rtn/aux": 0x40}["lr" if p[1] == "lr" else "/".join(p[1:3])]
            return (c, "send") if p[-1] == "level" else (c, {"fader": "fader", "on": "mute"}.get(p[-1]))
        except (KeyError, IndexError, ValueError):
            return None, None

    @staticmethod
    def src(c, what):
        """(Qu 채널 번호, 종류) → 앱 주소"""
        if 0x20 <= c <= 0x3F:
            n = c - 0x20 + 1
            return {"fader": f"/ch/{n:02d}/mix/fader", "mute": f"/ch/{n:02d}/mix/on", "send": f"/ch/{n:02d}/mix/07/level",
                    "gain": f"/headamp/{n:02d}/gain", "solo": f"/-stat/solosw/{n:02d}"}.get(what)
        base = {0x67: "/lr/mix", 0x08: "/rtn/1/mix", 0x40: "/rtn/aux/mix"}.get(c)
        if not base:
            return None
        if what == "solo":
            return {0x40: "/-stat/solosw/81", 0x08: "/-stat/solosw/82"}.get(c)
        if what == "send":
            return base + "/07/level" if c == 0x40 else None
        return {"fader": base + "/fader", "mute": base + "/on"}.get(what)

    def known(self, address):
        c, what = self.dst(address)
        return what is not None and self.src(c, what) == address and not (0x20 <= c <= 0x3F and c - 0x20 >= self.model.n)

    def connect(self, timeout):
        self.done.clear()
        self.name = ""
        self.open(timeout)
        self.raw(0xF0, *QU_HEAD, 0x7F, 0x10, 0x00, 0xF7)          # 지금 상태를 모두 보내 달라고 함 (답에 모델과 미디 채널이 들어 있음)
        end = time.monotonic() + timeout
        while not self.name and time.monotonic() < end and self.sock:
            time.sleep(0.02)
        if not self.name:
            return False
        self.done.wait(4.0)
        return self.sock is not None

    def on_midi(self, m):
        if m[0] == "sysex":
            b = m[1]
            if b[:7] != bytes(QU_HEAD):
                return
            if b[8] == 0x11:
                name, self.__dict__["model"] = QU_BOX.get(b[9], ("Qu", QU))
                self.ch = b[7] & 15
                self.name = name
            elif b[8] == 0x14:
                self.done.set()
        elif m[0] == "note" and m[1] == self.ch:
            a = self.src(m[2], "mute")
            if a and m[3]:                                          # 세기 0과 노트 오프는 뜻이 없음
                self.learn(a, 0 if m[3] >= 0x40 else 1, 0)
        elif m[0] == "cc" and m[1] == self.ch:
            r = self.nrpn_in(*m[1:])
            if not r:
                return
            c, i, va, vx = r
            if i == 0x17:
                a, v, tol = self.src(c, "fader"), db_to_v(interp(va, QU_FADER)), 0.007
            elif i == 0x19:
                a, v, tol = self.src(c, "gain"), va / 127, 0.005
            elif i == 0x51:
                a, v, tol = self.src(c, "solo"), 1 if va else 0, 0
            elif i == 0x20 and vx == 0x10:
                a, v, tol = self.src(c, "send"), db_to_v(interp(va, QU_FADER)), 0.007
            else:
                return
            if a:
                self.learn(a, v, tol)

    def nrpn(self, c, i, va, vx):
        b = 0xB0 | self.ch
        self.raw(b, 0x63, c, b, 0x62, i, b, 0x06, va, b, 0x26, vx)

    def push(self, address, value):
        c, what = self.dst(address)
        if what == "mute":
            n = 0x90 | self.ch
            self.raw(n, c, 0x3F if value else 0x7F, n, c, 0)
        elif what == "gain":
            self.nrpn(c, 0x19, round(value * 127), 0)
        elif what == "solo":
            self.nrpn(c, 0x51, 1 if value else 0, 0)
        else:
            va = 0 if value <= 0 else max(1, round(interp(v_to_db(value), [(d, x) for x, d in QU_FADER])))
            if self.sent.get((address, "va")) != va:                 # Qu의 눈금(128칸)이 그대로면 보내지 않는다
                self.sent[(address, "va")] = va
                self.nrpn(c, 0x17 if what == "fader" else 0x20, va, 0x07 if what == "fader" else 0x10)

    def learn(self, address, value, tol=0.004):
        self.sent.pop((address, "va"), None)
        super().learn(address, value, tol)

    def tick(self):
        if time.monotonic() - self.last_fe > 1:
            self.last_fe = time.monotonic()
            self.raw(0xFE)


SQ_AUDIO = [(0, -144.0)] + [(vc + vf / 128, float(db)) for db, vc, vf in (
    (-89, 0x01, 64), (-85, 0x02, 0), (-80, 0x02, 64), (-75, 0x03, 64), (-70, 0x04, 0), (-65, 0x05, 0), (-60, 0x06, 0), (-55, 0x07, 0),
    (-50, 0x08, 0), (-45, 0x0C, 0), (-40, 0x0F, 64), (-38, 0x12, 64), (-36, 0x15, 64), (-35, 0x17, 0), (-34, 0x19, 0), (-33, 0x1A, 64),
    (-32, 0x1C, 0), (-31, 0x1D, 64), (-30, 0x1F, 0), (-29, 0x20, 64), (-28, 0x22, 0), (-27, 0x23, 64), (-26, 0x25, 0), (-25, 0x26, 64),
    (-24, 0x28, 64), (-23, 0x2A, 0), (-22, 0x2B, 64), (-21, 0x2D, 0), (-20, 0x2E, 64), (-19, 0x30, 0), (-18, 0x31, 64), (-17, 0x33, 0),
    (-16, 0x34, 64), (-15, 0x36, 0), (-14, 0x38, 0), (-13, 0x39, 64), (-12, 0x3B, 0), (-11, 0x3C, 64), (-10, 0x3E, 0), (-9, 0x41, 64),
    (-8, 0x44, 64), (-7, 0x48, 0), (-6, 0x4B, 0), (-5, 0x4E, 64), (-4, 0x52, 64), (-3, 0x56, 64), (-2, 0x5A, 0), (-1, 0x5E, 0), (0, 0x62, 0),
    (1, 0x65, 64), (2, 0x69, 0), (3, 0x6C, 64), (4, 0x70, 0), (5, 0x73, 64), (6, 0x75, 64), (7, 0x78, 0), (8, 0x7A, 64), (9, 0x7D, 0),
    (10, 0x7F, 64))]
SQ_ZERO, SQ_PER_DB = 15196, (16383 - 15196) / 10       # 곧은 눈금(Linear taper): 0 dB = 76 5C, +10 dB = 7F 7F


class SqLink(MidiTcpLink):
    """SQ-5·6·7·Rack — 제조사 문서 "SQ MIDI Protocol Issue 5".  Qu-5·6·7과 CQ도 번호가 같은 식이라 아래에서 이어받는다.
    페이더 눈금은 믹서 설정(NRPN Fader Law)에 따라 두 가지라, 읽은 값을 보고 스스로 고른다.
    게인과 솔로는 문서에 없다."""
    model = SQ
    AUX, FX_MUTE, CHANNELS = None, 0x3C, range(16)

    def __init__(self, ip, port=None):
        super().__init__(ip, port)
        self.law = None                  # "audio" · "linear" · None(아직 모름)
        self.pend, self.levels, self.to_addr = {}, {}, {}
        self.table = self.make_table()
        self.to_addr = {p: a for a, p in self.table.items()}
        self.asked = 0.0

    def make_table(self):
        N = lambda msb, lsb, add=0: (msb << 7 | lsb) + add
        t = {"/lr/mix/on": N(0, 0x44), "/lr/mix/fader": N(0x4F, 0), "/rtn/1/mix/on": N(0, self.FX_MUTE), "/rtn/1/mix/fader": N(0x40, 0x3C)}
        strips = [(f"/ch/{c:02d}/mix", c - 1) for c in range(1, self.model.n + 1)]
        if self.AUX is not None:
            strips.append(("/rtn/aux/mix", self.AUX))
        for a, i in strips:
            t.update({a + "/on": N(0, i), a + "/fader": N(0x40, i), a + "/07/level": N(0x4C, 0x14, i * 4)})
        return t

    def known(self, address):
        return address in self.table

    def connect(self, timeout):
        self.open(timeout)
        self.ch = None
        self.law, self.pend, self.levels = None, {}, {}
        p = self.table["/lr/mix/on"]
        for c in self.CHANNELS:              # 믹서가 쓰는 미디 채널을 모르니 채널마다 물어보고, 답한 채널을 쓴다
            self.get(p, c)
        end = time.monotonic() + max(timeout, 1.5)
        while self.ch is None and time.monotonic() < end and self.sock:
            time.sleep(0.02)
        if self.ch is None:
            self.ch = 0
            return False
        for i, p in enumerate(self.table.values()):
            self.get(p)
            if i % 40 == 39:
                time.sleep(0.02)
        end = time.monotonic() + 3
        while len(self.cache) + len(self.levels) < len(self.table) and time.monotonic() < end and self.sock:
            time.sleep(0.02)
        self.settle()
        return self.sock is not None

    def get(self, p, ch=None):
        b = 0xB0 | (self.ch if ch is None else ch)
        self.raw(b, 0x63, p >> 7, b, 0x62, p & 127, b, 0x60, 0x7F)

    def ask_value(self, address):
        self.get(self.table[address])

    def on_midi(self, m):
        if m[0] != "cc":
            return
        r = self.nrpn_in(*m[1:])
        if not r:
            return
        p, val = r[0] << 7 | r[1], r[2] << 7 | r[3]
        a = self.to_addr.get(p)
        if self.ch is None and a == "/lr/mix/on":
            self.ch = m[1]
        if not a or m[1] != self.ch:
            return
        if a.endswith("/on"):
            self.learn(a, 0 if r[3] else 1, 0)
        elif self.law is None or not self.up:
            with self.cv:
                self.levels[a] = val          # 눈금 종류를 정한 뒤에 옮긴다
        else:
            if self.law == "audio" and val & 127 not in (0, 64):
                self.set_law("linear")        # 이 값은 곧은 눈금에서만 나온다
            self.learn(a, self.level_v(val), 0.006)

    def settle(self):
        """읽어 온 값들로 눈금 종류를 정한다: 굽은 눈금(Audio)은 뒤 숫자가 00이나 40뿐이다"""
        with self.cv:
            lv, self.levels = self.levels, {}
        if self.law is None:
            tell = [v for v in lv.values() if v]
            self.law = "linear" if any(v & 127 not in (0, 64) for v in tell) else "audio" if tell else "linear"
        for a, v in lv.items():
            self.learn(a, self.level_v(v), 0.006)

    def set_law(self, law):
        self.law = law
        print(tr("믹서의 페이더 눈금을 Linear로 바꿔 읽습니다", "Reading the mixer's faders with the Linear law"))
        for p in [p for a, p in self.table.items() if not a.endswith("/on")]:
            self.get(p)

    def level_v(self, val):
        if val <= 0:
            return 0.0
        if self.law == "audio":
            return db_to_v(interp(val / 128, SQ_AUDIO))
        return db_to_v((val - SQ_ZERO) / SQ_PER_DB)

    def level_raw(self, v):
        if v <= 0:
            return 0
        db = v_to_db(v)
        if self.law == "audio":
            x = round(interp(db, [(d, y) for y, d in SQ_AUDIO]) * 2)
            return min(0x7F << 7 | 64, max(1, x) * 64)
        return int(min(16383, max(1, round(SQ_ZERO + db * SQ_PER_DB))))

    def push(self, address, value):
        p = self.table[address]
        b = 0xB0 | self.ch
        val = (0 if value else 1) if address.endswith("/on") else self.level_raw(value)
        self.raw(b, 0x63, p >> 7, b, 0x62, p & 127, b, 0x06, val >> 7, b, 0x26, val & 127)

    def tick(self):
        if time.monotonic() - self.asked > 3:            # 살아 있는지 확인
            self.asked = time.monotonic()
            self.get(self.table["/lr/mix/on"])


class Qu5Link(SqLink):
    """Qu-5·6·7 — 제조사 문서 "Qu-5/6/7 MIDI Protocol Issue 2". AUX 자리 = ST1"""
    model, AUX = QU5, 0x20


class CqLink(SqLink):
    """CQ-12T·18T·20B — 제조사 문서 "CQ MIDI Protocol V1.2". 미디 채널은 늘 1, 한 번에 하나만 연결된다. AUX 자리 = ST1"""
    model, AUX, FX_MUTE, CHANNELS = CQ, 0x18, 0x51, (0,)
    NOTE = ("한 번에 하나만 연결됩니다", "One connection at a time")


# ---------------------------------------------------------------- OSC (UDP)
def osc_pack(address, *args):
    from pythonosc.osc_message_builder import OscMessageBuilder
    b = OscMessageBuilder(address=address)
    for a in args:
        b.add_arg(a)
    return b.build().dgram


def osc_read(data):
    from pythonosc.osc_message import OscMessage
    return OscMessage(data)


class WingLink(CachedLink):
    """Behringer WING — 제조사 문서 "WING Remote Protocols V3.0.6" (OSC, UDP 2223).
    메인 = /main/1, AUX 자리 = /aux/1, 리버브 = FX1을 끼워 둔 버스(보통 버스 하나의 인서트).
    바뀐 값은 구독(/*S)으로 받는데, WING은 구독을 한 프로그램에만 준다."""
    model, PORT = WING, 2223
    NOTE = ("바뀐 값 알림은 한 프로그램만 받습니다", "Only one app at a time gets live updates")

    def __init__(self, ip, port=None):
        super().__init__(ip, port)
        self.sock, self.fx_bus = None, None
        self.waits, self.heard = {}, 0.0
        self.set_map()

    def set_map(self):
        def strip(a, w):
            return {a + "/fader": (w + "/fdr", "db"), a + "/on": (w + "/mute", "not")}
        t = strip("/lr/mix", "/main/1") | strip("/rtn/aux/mix", "/aux/1")
        t.update({"/headamp/81/gain": ("/aux/1/in/set/$g", "gain"), "/-stat/solosw/81": ("/aux/1/$solo", "int")})
        for c in range(1, self.model.n + 1):
            t.update(strip(f"/ch/{c:02d}/mix", f"/ch/{c}"))
            t[f"/headamp/{c:02d}/gain"] = (f"/ch/{c}/in/set/$g", "gain")
            t[f"/-stat/solosw/{c:02d}"] = (f"/ch/{c}/$solo", "int")
        if self.fx_bus:
            t.update(strip("/rtn/1/mix", f"/bus/{self.fx_bus}"))
            t["/-stat/solosw/82"] = (f"/bus/{self.fx_bus}/$solo", "int")
            for c in range(1, self.model.n + 1):
                t[f"/ch/{c:02d}/mix/07/level"] = (f"/ch/{c}/send/{self.fx_bus}/lvl", "db")
            t["/rtn/aux/mix/07/level"] = (f"/aux/1/send/{self.fx_bus}/lvl", "db")
        self.map, self.back = t, {w: (a, k) for a, (w, k) in t.items()}

    def known(self, address):
        return address in self.map

    def shown(self, address):
        return self.map.get(address, (address,))[0]

    def connect(self, timeout):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("", 0))
        self.sock.settimeout(1.0)
        s, self.heard = self.sock, time.monotonic()
        threading.Thread(target=self.read, args=(s,), daemon=True).start()
        r = None
        for _ in range(3):
            r = self.ask("/?", timeout / 3)
            if r is not None:
                break
        if r is None:
            return False
        parts = [x.strip() for x in str(r).split(",")]            # "WING,주소,이름,모델,번호,펌웨어"
        self.name = "WING"
        if len(parts) >= 4 and "rack" in parts[3].lower():
            self.name = "WING Rack"
        elif len(parts) >= 4 and "compact" in parts[3].lower():
            self.name = "WING Compact"
        self.fx_bus = self.find_fx()
        self.set_map()
        self.sub = 0.0
        self.renew()
        return True

    def find_fx(self):
        """FX1이 끼워져 있는 버스 (없으면 None)"""
        for b in range(1, 17):
            for ins in ("preins", "postins"):
                if self.ask(f"/bus/{b}/{ins}/ins", 0.25) == "FX1":
                    return b
        return None

    def ask(self, address, timeout):
        """값을 묻고 기다린다 (마지막 값 = 실제 단위)"""
        ev = threading.Event()
        box = []
        self.waits.setdefault(address, []).append((ev, box))
        try:
            self.out(address)
            ev.wait(timeout)
        finally:
            self.waits[address].remove((ev, box))
        return box[0] if box else None

    def out(self, address, *args):
        s = self.sock
        if s:
            try:
                s.sendto(osc_pack(address, *args), self.addr)
            except OSError:
                pass                      # 랜이 잠깐 끊긴 것은 아래 살아 있는지 확인에서 잡는다

    def renew(self):
        self.sub = time.monotonic()
        self.out("/*S")
        self.out("/main/1/mute")

    def read(self, s):
        while self.sock is s:
            try:
                data, a = s.recvfrom(8192)
            except socket.timeout:
                data = None
            except OSError:
                if self.sock is not s:
                    return
                time.sleep(0.2)            # 윈도우는 상대가 없으면 받을 때 오류를 낸다
                data = None
            if data and a[0] == self.addr[0]:
                self.heard = time.monotonic()
                try:
                    m = osc_read(data)
                except Exception:
                    m = None
                if m is not None and m.params:
                    v = m.params[-1]
                    for ev, box in list(self.waits.get(m.address, ())):
                        box.append(v)
                        ev.set()
                    self.got(m.address, v)
            if self.up:
                if time.monotonic() - self.sub > 4:                # 구독은 10초면 끝난다
                    self.renew()
                if time.monotonic() - self.heard > 12:
                    self.lost()
                    return

    def got(self, w, v):
        if w not in self.back or isinstance(v, (str, bytes)):
            return
        a, k = self.back[w]
        lo, hi = self.model.gain
        self.learn(a, {"db": lambda: db_to_v(v), "not": lambda: 0 if v else 1, "int": lambda: int(v),
                       "gain": lambda: min(1.0, max(0.0, (v - lo) / (hi - lo)))}[k](), 0.003 if k in ("db", "gain") else 0)

    def ask_value(self, address):
        self.out(self.map[address][0])

    def push(self, address, value):
        w, k = self.map[address]
        if k == "db":
            if w.endswith("/lvl") and value > 0:
                self.out(w[:-3] + "on", 1)                         # 보내기마다 켜기 스위치가 따로 있다
            self.out(w, float(round(v_to_db(value), 2)))
        elif k == "gain":
            self.out(w, float(round(self.model.gain_db(value) * 2) / 2))
        else:
            self.out(w, int(not value) if k == "not" else int(value))

    def drop(self):
        s, self.sock = self.sock, None
        if s:
            try:
                s.close()
            except OSError:
                pass


class XWatch:
    """X AIR·X32에서 바뀐 값을 받는다: 따로 연 소켓으로 /xremote를 8초마다 보내면 믹서가 바뀐 값을 알려 준다.
    link는 앱의 OscLink·X32Link (보내기와 묻기는 그대로 link가 한다)."""

    def __init__(self, link, on_change):
        self.link, self.on_change, self.on = link, on_change, True
        self.sent, self.late = {}, {}
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("", 0))
        self.sock.settimeout(1.0)
        threading.Thread(target=self.run, daemon=True).start()

    def mine(self, address, value):
        """내가 보낸 값은 메아리로 돌아와도 무시한다"""
        self.sent[address] = (time.monotonic(), value)
        self.late.pop(address, None)

    def run(self):
        last = -99.0
        while self.on:
            if time.monotonic() - last > 8:
                last = time.monotonic()
                try:
                    self.sock.sendto(osc_pack("/xremote"), self.link.addr)
                except OSError:
                    pass
            for x, (t, v) in list(self.late.items()):
                if time.monotonic() > t:
                    self.late.pop(x, None)
                    self.sent.pop(x, None)
                    self.on_change(x, v)
            try:
                self.sock.settimeout(0.2 if self.late else 1.0)
                data, a = self.sock.recvfrom(8192)
                m = osc_read(data)
            except Exception:
                if not self.on:
                    return
                continue
            if a[0] != self.link.addr[0] or not m.params or not isinstance(m.params[0], (int, float)):
                continue
            for x in self.link.internal(m.address):
                t, v = self.sent.get(x, (-9.0, None))
                self.late.pop(x, None)
                if v is not None and abs(v - m.params[0]) < 0.002:
                    continue
                if time.monotonic() - t < CachedLink.ECHO:
                    self.late[x] = (t + CachedLink.ECHO, m.params[0])        # 메아리인지 믹서에서 만진 것인지는 조금 뒤에 다시 본다
                    continue
                self.sent.pop(x, None)
                self.on_change(x, m.params[0])

    def close(self):
        self.on = False
        try:
            self.sock.close()
        except OSError:
            pass


# ---------------------------------------------------------------- 고를 수 있는 믹서 (화면의 카드)
class Card:
    def __init__(self, kind, maker, name, models, channels, state="new", link=None, note=None, doc=("제조사 문서", "Maker's document")):
        self.kind, self.maker, self.name, self.models, self.channels = kind, maker, name, models, channels
        self.state, self.link, self.note, self.doc = state, link, note, doc

    @property
    def model(self):
        return MODELS.get(self.kind)


CARDS = [
    Card("qu", "Allen & Heath", "Qu", "16 · 24 · 32 · Pac · SB", 32, link=QuLink,
         note=("한 번에 하나만 연결됩니다", "One connection at a time", "Qu의 랜 미디를 쓰는 다른 앱은 끄십시오", "Close other apps that use the Qu's network MIDI")),
    Card("sq", "Allen & Heath", "SQ", "5 · 6 · 7 · Rack", 48, link=SqLink),
    Card("wing", "Behringer", "WING", "WING · Compact · Rack", 40, link=WingLink,
         note=("바뀐 값은 한 프로그램만 받습니다", "One app gets live updates", "WING에 붙는 다른 제어 앱은 끄십시오", "Close other apps that control the WING")),
    Card("xair", "Behringer · Midas", "XR18 · MR18", "X AIR · M AIR", 16, state="has"),
    Card("x32", "Behringer · Midas", "X32 · M32", "X32 · M32", 32, state="has"),
    Card("qu5", "Allen & Heath", "Qu-5 · 6 · 7", "Qu-5 · 5D · 6 · 6D · 7 · 7D", 32, link=Qu5Link),
    Card("cq", "Allen & Heath", "CQ", "12T · 18T · 20B", 16, link=CqLink,
         note=("한 번에 하나만 연결됩니다", "One connection at a time", "CQ의 랜 미디를 쓰는 다른 앱은 끄십시오", "Close other apps that use the CQ's network MIDI")),
]
LINKS = {c.kind: c.link for c in CARDS if c.link}
CARD = {c.kind: c for c in CARDS}


# ---------------------------------------------------------------- 네트워크에서 찾기 (새 믹서)
def scan(ips, timeout=2.0):
    """같은 대역에서 WING과 Allen & Heath 믹서를 찾는다 → [(ip, 이름, 모델, 종류)]
    Allen & Heath는 연결을 하나만 받는 기종이 있어, 사용자가 '찾기'를 눌렀을 때만 두드린다."""
    import select
    found, tcp, udp = {}, {}, None
    try:
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        udp.bind(("", 0))
        udp.setblocking(False)
    except OSError:
        udp = None
    hosts = []
    for ip in ips:
        base = ip.rsplit(".", 1)[0]
        hosts += [f"{base}.{n}" for n in range(1, 255) if f"{base}.{n}" not in ips]
    end = time.monotonic() + timeout
    for h in hosts:
        if udp:
            try:
                udp.sendto(b"WING?", (h, 2222))
            except OSError:
                pass
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setblocking(False)
            s.connect_ex((h, MidiTcpLink.PORT))
            tcp[s] = h
        except OSError:
            continue
    opened = []
    while time.monotonic() < end and (tcp or udp):
        ws = list(tcp)
        for i in range(0, max(1, len(ws)), 200):                   # select는 한 번에 많이 못 본다(윈도우 512)
            part = ws[i:i + 200]
            try:
                r, w, x = select.select([udp] if udp else [], part, part, 0.05)
            except (OSError, ValueError):
                r, w, x = [], [], []
            for s in set(w) | set(x):
                h = tcp.pop(s)
                if s.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR) == 0 and s not in x:
                    opened.append(h)
                s.close()
            if r:
                try:
                    data, a = udp.recvfrom(1024)
                    p = data.decode("utf-8", "replace").split(",")
                    if p[0].startswith("WING"):
                        found[a[0]] = (a[0], p[2] if len(p) > 2 else "", p[3] if len(p) > 3 else "WING", "wing")
                except OSError:
                    pass
    for s in tcp:
        s.close()
    if udp:
        udp.close()
    for h in opened:
        found[h] = (h, "", *identify_ah(h))
    return list(found.values())


def identify_ah(ip):
    """51325번에서 답하는 믹서가 Qu인지 SQ 계열인지 → (모델 이름, 종류)"""
    k = QuLink(ip)
    try:
        if k.alive(1.0):
            return k.name, "qu"
    finally:
        k.close()
    time.sleep(0.3)
    return "Allen & Heath", "sq"            # SQ·Qu-5/6/7·CQ는 문서에 모델을 묻는 방법이 없어 사용자가 고른다

"""
이슈타 믹서 (Issuuta Mixer)  — macOS판
M-VAVE SMC-Mixer  ->  Behringer XR18·X18, Midas MR18, Behringer X32(M32) 디지털 믹서 원격 조작

실행: ISSUUTA-MIXER(MAC) 앱 (애플 실리콘·인텔 겸용) 또는 이 파일을 Python 3.12로 실행
연결: SMC-Mixer = USB 케이블 또는 블루투스 / 믹서 = Wi-Fi·랜선(기본 IP 192.168.1.1, 못 찾으면 스스로 찾음)

조작 (SMC-Mixer DAW 모드)
    페이더 1~5   현재 뱅크 채널 볼륨 (뱅크1: CH1~5, 뱅크2: CH6~10, 뱅크3: CH11~15, 뱅크4: CH16 / X32는 32채널, 뱅크 7개)
    페이더 6·7·8 AUX(스테레오 Aux 입력) · FX1 리턴(리버브) · Main LR  — 뱅크와 상관없이 고정
    노브 1~5     채널 게인(마이크 프리앰프, 한 칸 0.5dB)   / 노브 6  AUX(MR) 게인(입력 17·18)  / 노브 7·8  FX1(Effect)·Main LR 볼륨(한 칸 0.5dB)
    M 1~5        채널 뮤트                                 / M 6~8     AUX·FX1·Main 뮤트
    S 1~5        채널 솔로                                 / S 6·7     AUX·FX1 솔로
    R 1~5        채널 리버브(FX1) 보내기 켜기/끄기         / R 6 AUX 리버브 보내기 · R 8 리버브 전체 끄기·복원
    네모 1~7     볼륨 0 dB로 즉시 설정 (1~5는 누르는 동안 불 켜짐) / 네모 6·7·8  고정 채널 표시로 항상 켜짐
    ◀ ▶          키보드 좌우 방향키 (뱅크는 화면 위 '뱅크' 칸을 눌러 이동)
    ▲ ▼          맥 볼륨
    화면 전환    재생 버튼 줄 → 큐 프로그램, 페이더·노브·채널 버튼 → X-AIR Edit(실행 중이면) 또는 이 프로그램이 맨 앞으로
    재생 버튼 줄 (큐 프로그램 연동 시)  ▶ GO / ■ 일시정지·다시 재생 / ● 전체 정지(QLab 재생 중이면 불 켜짐) / ◀◀ 이전 큐 / ▶▶ 다음 큐

부가 기능
    새 버전 알림 켤 때 공개 저장소에서 맥용 새 버전이 있을 때만 한 줄 표시 (받기는 직접 누를 때만)
    튐 방지      페이더 위치가 실제 볼륨과 다르면 실제 위치에 맞출 때까지 반영하지 않음
    가상 믹서    믹서 없이 테스트 / 연결 중에는 미러 화면 (체크박스로 언제든 켜고 끔)
    배터리       블루투스 연결 시 직접, USB 연결 시 블루투스로 2분마다 잠깐 읽어서 잔량 표시 (기기가 지원할 때)
"""
import json
import math
import os
import queue
import sys
import traceback
import tkinter as tk
from tkinter import ttk, messagebox

IS_MAC = sys.platform == "darwin"                 # 맥이 아닌 곳에서는 화면만 확인할 수 있다 (개발용)
APP_NAME = "ISSUUTA-MIXER(MAC)"                   # 시스템 설정의 권한 목록에 보이는 이름
CFG_DIR = os.path.join(os.path.expanduser("~"), "Library", "Application Support", "SMC-X18")   # 예전 맥용과 같은 곳
try:
    os.makedirs(CFG_DIR, exist_ok=True)
except Exception:
    CFG_DIR = os.path.expanduser("~")
SETTINGS = os.path.join(CFG_DIR, "smc_x18_settings.json")


# ---------------------------------------------------------------- 화면 언어 (한국어 · 영어)
def pick_lang():
    """고른 언어가 저장돼 있으면 그것, 아니면 맥의 첫 번째 언어가 한국어일 때만 한국어 (GoPause와 같은 기준)"""
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            v = json.load(f).get("lang")
        if v in ("ko", "en"):
            return v
    except Exception:
        pass
    if IS_MAC:
        try:
            from Foundation import NSLocale
            return "ko" if str(NSLocale.preferredLanguages()[0]).lower().startswith("ko") else "en"
        except Exception:
            pass
    return "ko"


LANG = pick_lang()


def tr(ko, en):
    """지금 화면 언어의 글"""
    return ko if LANG == "ko" else en


class Both:
    """미리 만들어 두는 글(목록·표). 보여 주는 순간의 화면 언어로 나온다"""
    def __init__(self, ko, en):
        self.ko, self.en = ko, en

    def __str__(self):
        return tr(self.ko, self.en)

    def __format__(self, spec):
        return format(str(self), spec)

    def __add__(self, other):
        return str(self) + str(other)

    def __radd__(self, other):
        return str(other) + str(self)


FONT_UI = "Apple SD Gothic Neo" if IS_MAC else "Noto Sans CJK KR"
FONT_MONO = "Menlo" if IS_MAC else "DejaVu Sans Mono"
ERRLOG = os.path.join(CFG_DIR, "smc_x18_error.txt")


def fatal(msg):
    try:
        with open(ERRLOG, "w", encoding="utf-8") as f:
            f.write(msg)
    except Exception:
        pass
    try:
        r = tk.Tk()
        r.withdraw()
        messagebox.showerror(tr("이슈타 믹서 오류", "Issuuta Mixer error"), msg[-1500:])
        r.destroy()
    except Exception:
        pass
    sys.exit(1)


FROZEN = getattr(sys, "frozen", False)   # 앱으로 만들어 실행 중이면 True

try:
    import mido
    import rtmidi  # noqa: F401
    import pythonosc  # noqa: F401
except Exception:
    fatal(tr("필요한 부품을 불러오지 못했습니다. 소스로 실행할 때는 먼저 'pip install -r requirements-mac.txt'를 실행하십시오.\n\n",
             "Could not load the required parts. When running from source, first run 'pip install -r requirements-mac.txt'.\n\n") + traceback.format_exc())

X18_PORT, X32_PORT = 10024, 10023
NUM_CH = 16            # 화면에 한 번에 보이는 채널 수
MAX_CH = 32


class Model:
    """믹서 기종마다 다른 점. 앱 안에서는 X AIR(XR18·MR18) 주소를 그대로 쓰고, X32는 X32Link가 보내기 직전에 옮긴다."""

    def __init__(self, kind, name, n, aux_gain, aux_solo, fx_solo):
        self.kind, self.name, self.n = kind, name, n
        self.banks = [(a, min(a + 4, n)) for a in range(1, n + 1, 5)]     # 5채널씩
        self.aux_gain, self.aux_solo, self.fx_solo = aux_gain, aux_solo, fx_solo

    def first_shown(self, bank):
        """화면에 보일 16채널의 첫 번호: 뱅크 3개(15채널)마다 넘어간다"""
        return max(1, min(bank // 3 * 15 + 1, self.n - NUM_CH + 1))


XAIR = Model("xair", "XR18", 16, ("/headamp/17/gain", "/headamp/18/gain"), "17", "18")       # XR18·X18·MR18: AUX = 입력 17·18
X32 = Model("x32", "X32", 32, ("/rtn/aux/preamp/trim",), "33", "41")                        # X32·M32: AUX = AUX IN 1·2 (디지털 트림)
MODELS = {"xair": XAIR, "x32": X32}


class MidiThread:
    """MIDI 장치를 찾고 열고 닫는 일을 한 스레드에서만 한다.
    맥에서는 이 일을 화면 스레드에서 하면, 장치를 찾는 동안 화면 일이 끼어들어 앱이 꺼질 수 있다.
    또 같은 스레드에서만 불러야 나중에 꽂은 USB 컨트롤러도 목록에 나타난다."""

    def __init__(self):
        import threading
        self.q = queue.Queue()
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        while True:
            fn, box, done = self.q.get()
            try:
                box.append((True, fn()))
            except BaseException as e:
                box.append((False, e))
            done.set()

    def __call__(self, fn, *a, **k):
        import threading
        box, done = [], threading.Event()
        self.q.put((lambda: fn(*a, **k), box, done))
        if not done.wait(8):
            raise RuntimeError(tr("맥의 MIDI 기능이 답하지 않습니다", "macOS MIDI is not answering"))
        ok, v = box[0]
        if not ok:
            raise v
        return v


midi = MidiThread()

# Mackie Control 노트 번호
NOTE_MUTE = range(16, 24)
NOTE_BANK_LEFT, NOTE_BANK_RIGHT = 46, 47
NOTE_CH_LEFT, NOTE_CH_RIGHT = 48, 49
NOTE_CUR_LEFT, NOTE_CUR_RIGHT = 98, 99   # 방향키 ◀ ▶ (SMC-Mixer 실측)
CC_VPOT = range(16, 24)
NOTE_VOL_UP, NOTE_VOL_DOWN = 96, 97   # 방향키 ▲ ▼ → 맥 볼륨


def find_port(names, keyword):
    for n in names:
        if keyword.lower() in n.lower():
            return n
    return None


def local_ifaces():
    """이 맥의 네트워크 연결 목록 → [(이름, IP, 넷마스크, 방송 주소)]
    맥에서는 컴퓨터 이름으로 주소를 찾는 방법이 자주 실패해서, 시스템에 직접 물어본다."""
    import ctypes
    import ctypes.util
    import socket
    if not IS_MAC:
        try:
            ips = {i for i in socket.gethostbyname_ex(socket.gethostname())[2] if not i.startswith("127.")}
        except Exception:
            ips = set()
        return [("", ip, "255.255.255.0", ip.rsplit(".", 1)[0] + ".255") for ip in sorted(ips)]

    class SA(ctypes.Structure):
        _fields_ = [("len", ctypes.c_uint8), ("family", ctypes.c_uint8), ("data", ctypes.c_uint8 * 14)]

    class IFA(ctypes.Structure):
        pass
    IFA._fields_ = [("next", ctypes.POINTER(IFA)), ("name", ctypes.c_char_p), ("flags", ctypes.c_uint),
                    ("addr", ctypes.POINTER(SA)), ("netmask", ctypes.POINTER(SA)),
                    ("dstaddr", ctypes.POINTER(SA)), ("data", ctypes.c_void_p)]

    def ip_of(ptr, need_family=True):
        if not ptr or (need_family and ptr.contents.family != 2):         # AF_INET
            return None
        return ".".join(str(b) for b in ptr.contents.data[2:6])
    libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
    head, out = ctypes.POINTER(IFA)(), []
    if libc.getifaddrs(ctypes.byref(head)) != 0:
        return out
    try:
        cur = head
        while cur:
            i = cur.contents
            name = (i.name or b"").decode("utf-8", "replace")
            ip = ip_of(i.addr)
            up, broadcast, loopback = i.flags & 0x1, i.flags & 0x2, i.flags & 0x8
            if ip and up and broadcast and not loopback and not name.startswith(("awdl", "llw", "utun")):
                out.append((name, ip, ip_of(i.netmask, False) or "255.255.255.0", ip_of(i.dstaddr) or ""))
            cur = i.next
    finally:
        libc.freeifaddrs(head)
    return out


LOCALNET_BLOCKED = False     # 맥이 이 앱의 '로컬 네트워크' 사용을 막고 있는 것으로 보이면 True


def localnet_help():
    return tr(f"⚠ 맥이 로컬 네트워크 사용을 막고 있는 것 같습니다 → 허용할지 묻는 창이 떠 있으면 [허용]을 누르십시오. "
              f"없으면 시스템 설정 > 개인정보 보호 및 보안 > 로컬 네트워크에서 '{APP_NAME}'을 켜 주십시오.",
              f"⚠ macOS seems to be blocking local network access → if a window is asking, press [Allow]. "
              f"Otherwise turn on '{APP_NAME}' in System Settings > Privacy & Security > Local Network.")


PORTS = (X18_PORT, X32_PORT)


def find_x18(timeout=1.5):
    """같은 네트워크(랜선·와이파이)에 있는 믹서를 찾는다 → [(ip, 이름, 모델, 기종)]  (XR18·MR18은 10024, X32·M32는 10023번 포트)
    X-AIR Edit과 같은 방식: 모든 네트워크 연결로 '/xinfo'를 방송하고 답한 믹서의 주소를 받는다."""
    global LOCALNET_BLOCKED
    import errno
    import socket
    import time as _t
    from pythonosc.osc_message import OscMessage
    from pythonosc.osc_message_builder import OscMessageBuilder
    dgram = OscMessageBuilder(address="/xinfo").build().dgram
    ifaces = local_ifaces()
    local = {ip for _n, ip, _m, _b in ifaces}
    socks, sent, blocked = [], 0, 0
    for name, ip, mask, bcast in ifaces:
        try:
            sk = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sk.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            if IS_MAC:
                sk.setsockopt(socket.IPPROTO_IP, 25, socket.if_nametoindex(name))      # IP_BOUND_IF: 이 연결로만 내보냄
            sk.bind((ip, 0))
            sk.setblocking(False)
        except Exception:
            continue
        for t in dict.fromkeys(["255.255.255.255", bcast or ip.rsplit(".", 1)[0] + ".255"]):
            try:
                for port in PORTS:
                    sk.sendto(dgram, (t, port))
                sent += 1
            except OSError as e:
                if e.errno in (errno.EHOSTUNREACH, errno.EPERM, errno.EACCES):
                    blocked += 1
        if not ip.startswith("169.254."):
            # 공유기나 방화벽이 '방송'을 막는 곳이 있어서, 같은 대역의 주소 254개에 하나씩도 물어본다
            base = ip.rsplit(".", 1)[0]
            for n in range(1, 255):
                if f"{base}.{n}" in local:
                    continue
                try:
                    for port in PORTS:
                        sk.sendto(dgram, (f"{base}.{n}", port))
                except OSError:
                    pass
        socks.append(sk)
    LOCALNET_BLOCKED = IS_MAC and blocked > 0 and sent == 0
    found, end = {}, _t.time() + timeout
    while socks and _t.time() < end:
        for sk in socks:
            try:
                data, addr = sk.recvfrom(4096)
            except Exception:
                continue
            if addr[0] in local or addr[0].startswith("127."):
                continue
            try:
                m = OscMessage(data)
            except Exception:
                continue
            if m.address == "/xinfo":
                pr = list(m.params) + ["", "", ""]
                found[addr[0]] = (addr[0], str(pr[1]), str(pr[2]), "x32" if addr[1] == X32_PORT else "xair")
        _t.sleep(0.03)
    for sk in socks:
        try:
            sk.close()
        except Exception:
            pass
    return list(found.values())


class OscLink:
    """XR18·MR18(X AIR 계열)과 OSC 송수신 (같은 소켓으로 보내고 응답도 받음)"""
    model = XAIR

    def __init__(self, ip, port=X18_PORT):
        import socket
        import threading
        self.addr = (ip, port)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("", 0))
        self.lock = threading.Lock()

    @staticmethod
    def _build(address, value=None):
        from pythonosc.osc_message_builder import OscMessageBuilder
        b = OscMessageBuilder(address=address)
        if value is not None:
            b.add_arg(value)
        return b.build().dgram

    def send_message(self, address, value):
        with self.lock:
            self.sock.sendto(self._build(address, value), self.addr)

    def query(self, address, timeout=0.3, index=0):
        """값 요청 -> 응답 값(없으면 None)"""
        from pythonosc.osc_message import OscMessage
        import time as _t
        with self.lock:
            self.sock.settimeout(timeout)
            try:
                self.sock.sendto(self._build(address), self.addr)
                end = _t.time() + timeout
                while _t.time() < end:
                    data, _ = self.sock.recvfrom(4096)
                    try:
                        m = OscMessage(data)
                    except Exception:
                        continue
                    if m.address == address and len(m.params) > index:
                        return m.params[index]
            except Exception:
                return None
            finally:
                self.sock.settimeout(None)
        return None

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


    def prepare(self):
        """연결된 뒤 한 번: 기종마다 미리 읽어 둘 것 (X AIR 계열은 없음)"""

    def shown(self, address):
        """기록 칸에 보여 줄 실제 주소"""
        return address


class X32Link(OscLink):
    """X32·M32와 OSC 송수신. X AIR 주소로 들어온 명령을 X32 주소로 옮긴다.
      Main LR → /main/st, AUX → AUX IN 1·2, FX1 리턴 → FX RTN 1·2(왼쪽·오른쪽),
      리버브 보내기 → FX1에 연결된 버스(보통 13), 채널 게인 → 그 채널에 연결된 프리앰프(없으면 디지털 트림)"""
    model = X32
    PAIRS = {"/lr/mix": ("/main/st/mix",), "/rtn/aux/mix": ("/auxin/01/mix", "/auxin/02/mix"), "/rtn/1/mix": ("/fxrtn/01/mix", "/fxrtn/02/mix"),
             "/rtn/aux/preamp/trim": ("/auxin/01/preamp/trim", "/auxin/02/preamp/trim"),
             "/-stat/solosw/33": ("/-stat/solosw/33", "/-stat/solosw/34"), "/-stat/solosw/41": ("/-stat/solosw/41", "/-stat/solosw/42")}

    def __init__(self, ip, port=X32_PORT):
        super().__init__(ip, port)
        self.fx_bus = None         # FX1에 신호를 보내는 버스 번호 (버스로 연결돼 있지 않으면 None)
        self.ha = {}               # 채널 → 프리앰프 번호 (None = 프리앰프 없음 → 디지털 트림). 못 읽은 채널은 없음
        self._ha_t = {}

    def prepare(self):
        v = super().query("/fx/1/source/l")
        self.fx_bus = int(v) if v is not None and 1 <= int(v) <= 16 else None
        self.ha = {}
        for c in range(1, X32.n + 1):
            self.read_ha(c)

    def read_ha(self, c, timeout=0.3):
        """채널의 게인이 어느 프리앰프인지 읽는다. 바뀌었으면 True (믹서에서 입력 연결을 바꾼 경우)"""
        import time as _t
        v = super().query(f"/-ha/{c - 1:02d}/index", timeout)
        if v is None:
            return False
        old = self.ha.get(c, "?")
        self.ha[c] = int(v) if 0 <= int(v) <= 127 else None
        self._ha_t[c] = _t.monotonic()
        return old != self.ha[c]

    def check_ha(self, c):
        """노브를 돌릴 때: 마지막으로 읽은 지 1초가 넘었으면 다시 확인 (다른 채널의 게인을 바꾸지 않게)"""
        import time as _t
        return _t.monotonic() - self._ha_t.get(c, -9) > 1 and self.read_ha(c, 0.15)

    def addrs(self, address):
        """X AIR 주소 → 실제 X32 주소들 (없으면 빈 목록)"""
        fx = f"/{FX_BUS}/level"
        if address.endswith(fx):
            if not self.fx_bus:
                return []
            return [a + f"/{self.fx_bus:02d}/level" for a in self.addrs(address[:-len(fx)])]
        if address.startswith("/headamp/"):
            c = int(address.split("/")[2])
            if c not in self.ha:
                return []
            h = self.ha[c]
            return [f"/ch/{c:02d}/preamp/trim" if h is None else f"/headamp/{h:03d}/gain"]
        for k, v in self.PAIRS.items():
            if address == k or address.startswith(k + "/"):
                return [a + address[len(k):] for a in v]
        return [address]

    def send_message(self, address, value):
        fx = address.endswith(f"/{FX_BUS}/level")
        for a in self.addrs(address):
            if fx and value > 0:
                super().send_message(a[:-len("level")] + "on", 1)      # X32는 보내기마다 켜기 스위치가 따로 있다
            super().send_message(a, value)

    def query(self, address, timeout=0.3, index=0):
        a = self.addrs(address)
        if not a:
            return None
        v = super().query(a[0], timeout, index)
        if v and address.endswith(f"/{FX_BUS}/level") and super().query(a[0][:-len("level")] + "on", timeout) == 0:
            return 0.0             # 보내기가 꺼져 있으면 소리는 가지 않는다
        return v

    def shown(self, address):
        return " · ".join(self.addrs(address)) or address


class TeeOsc:
    """실제 믹서로 보내면서, 페이더 화면(가상 믹서)에도 똑같이 보냄. kind: auto(답하는 기종) · xair · x32"""

    def __init__(self, ip, kind="auto"):
        self.links = {"xair": OscLink(ip), "x32": X32Link(ip)}
        self.kind = kind if kind in ("xair", "x32") else "auto"
        self.real = self.links["x32" if kind == "x32" else "xair"]
        self.name = ""           # 답한 믹서의 모델 이름 (XR18 · MR18 · X32 …)
        self.fake = None
        self.real_ok = None      # None = 아직 확인 전

    found_ip = None      # 자동으로 찾아 바꾼 믹서 주소 (App이 IP 칸에 반영)

    @property
    def model(self):
        return self.real.model

    @property
    def trim_ch(self):
        """게인 대신 디지털 트림(±18 dB)을 쓰는 채널 (X32에서 프리앰프에 연결되지 않은 채널)"""
        return {c for c, h in getattr(self.real, "ha", {}).items() if h is None} if self.real_ok else set()

    @property
    def fx_ok(self):
        return not self.real_ok or getattr(self.real, "fx_bus", 7) is not None

    def shown(self, address):
        return self.real.shown(address)

    def kinds(self):
        return ("xair", "x32") if self.kind == "auto" else (self.kind,)

    def ask(self, timeout):
        """적어 둔 주소에서 답하는 기종이 있으면 그 기종으로 정한다"""
        for k in self.kinds():
            if self.links[k].query("/lr/mix/on", timeout=timeout) is not None:
                self.real = self.links[k]
                return True
        return False

    def probe(self):
        self.real_ok = self._probe()
        if self.real_ok:
            self.name = str(OscLink.query(self.real, "/xinfo", 0.3, 2) or self.model.name)
            self.real.prepare()
        return self.real_ok

    def _probe(self):
        if self.ask(0.6):
            return True
        ok = self.real_ok = False
        # 적어 둔 IP에서 답이 없으면 네트워크에서 믹서를 직접 찾는다 (와이파이 ↔ 랜선 전환 시 IP가 바뀜)
        print(tr(f"{self.real.addr[0]} 에서 믹서 응답이 없어 네트워크에서 믹서를 찾는 중...", f"No answer from a mixer at {self.real.addr[0]}. Searching the network for a mixer..."))
        try:
            mixers = [m for m in find_x18() if m[3] in self.kinds()]
        except Exception as e:
            mixers = []
            print(tr(f"(믹서 찾기 실패: {e})", f"(Mixer search failed: {e})"))
        if mixers:
            ip, name, model, _kind = mixers[0]
            if len(mixers) > 1:
                print(tr("믹서가 여러 대 보입니다: ", "More than one mixer found: ") + ", ".join(f"{m[0]} {m[2]} {m[1]}" for m in mixers) + tr(" → 첫 번째 사용", " → using the first one"))
            for k in self.links.values():
                k.addr = (ip, k.addr[1])
            ok = self.ask(0.8)
            if ok:
                self.found_ip = ip
                print(tr(f"믹서를 찾았습니다 ✔ {model} {name} — IP {ip} (IP 칸을 이 주소로 바꿨습니다)", f"Mixer found ✔ {model} {name} — IP {ip} (the IP box now shows this address)"))
        else:
            if LOCALNET_BLOCKED:
                print(localnet_help())
                return ok
            mine = [i[1] for i in local_ifaces()]
            print(tr("네트워크에서 믹서를 찾지 못했습니다. 이 맥의 주소: ", "No mixer found on the network. This Mac's address: ") + (", ".join(mine) or tr("없음", "none")))
            print(tr("  → 믹서의 IP를 왼쪽 '믹서 IP' 칸에 직접 넣어 보십시오. IP는 X-AIR Edit의 Setup > Connection, X32는 본체의 SETUP > network 화면에 있습니다.", "  → Type the mixer IP into the 'Mixer IP' box on the left. You can find it in X-AIR Edit under Setup > Connection, or on an X32 under SETUP > network."))
            if any(i.startswith("169.254.") for i in mine):
                print(tr("  → 이 맥 주소가 169.254.x.x 입니다: 랜선에 주소를 나눠 주는 장치(공유기)가 없다는 뜻입니다. "
                      "믹서와 맥을 랜선으로 직접 연결했다면 X-AIR Edit > Setup > LAN 에서 LAN Mode를 'DHCP Server'로 바꾸십시오. (X32는 본체의 SETUP > network 화면에서 이 컴퓨터와 같은 대역의 주소로 맞추십시오)", "  → This Mac's address is 169.254.x.x, which means nothing on the cable is handing out addresses (no router). "
                      "If the mixer is wired directly to the Mac, set LAN Mode to 'DHCP Server' in X-AIR Edit > Setup > LAN. (On an X32, set a matching address on the console under SETUP > network)"))
        return ok

    def set_fake(self, port):
        old, self.fake = self.fake, (OscLink("127.0.0.1", port) if port else None)
        if old:
            old.close()

    _send_warned = 0.0

    def send_message(self, address, value):
        try:
            # 믹서를 못 찾은 동안(가상 모드)에는 실제 주소로 보내지 않는다. 뒤늦게 연결됐을 때 볼륨이 튀지 않게,
            # 다시 찾으면 App이 현재 상태부터 읽고 나서 이어 준다.
            if self.real_ok is not False:
                self.real.send_message(address, value)
        except OSError as e:
            # 맥은 네트워크가 끊기면 보내는 즉시 오류를 낸다 → 가상 X18은 계속 움직이고, 안내는 10초에 한 번만
            import time as _t
            if _t.monotonic() - self._send_warned > 10:
                self._send_warned = _t.monotonic()
                print(tr(f"⚠ 믹서로 보내지 못했습니다 ({e.strerror}) — Wi-Fi·랜선 연결을 확인하십시오",
                         f"⚠ Could not send to the mixer ({e.strerror}) — check the Wi-Fi or cable connection"))
        f = self.fake
        if f:
            try:
                f.send_message(address, value)
            except Exception:
                pass

    def query(self, address, timeout=0.3):
        if self.real_ok is not False:
            v = self.real.query(address, timeout)
            if v is not None:
                return v
        f = self.fake
        if f and not self.real_ok:
            return f.query(address, timeout)
        return None

    def mirror(self, address, value):
        """페이더 화면에만 반영 (믹서에서 이미 함께 바뀐 값)"""
        if self.fake:
            try:
                self.fake.send_message(address, value)
            except Exception:
                pass

    def close(self):
        for k in self.links.values():
            k.close()
        if self.fake:
            self.fake.close()


NOTE_SOLO = range(8, 16)
NOTE_REC = range(0, 8)
NOTE_FINE = None       # 정밀 모드 버튼 사용 안 함 (버튼은 QLab에 사용)
# QLab 조작 (재생 버튼 줄)
NOTE_QL_PREV, NOTE_QL_NEXT, NOTE_QL_STOP, NOTE_QL_PLAY, NOTE_QL_PLAYING = 91, 92, 93, 94, 95
# 큐 프로그램 버튼 역할: ■(93) = 일시정지/다시 재생(불: 일시정지 중 켜짐), ●(95) = 전체 정지
NOTE_QL_PAUSE, NOTE_QL_STOPALL = NOTE_QL_STOP, NOTE_QL_PLAYING
QLAB_PORT = 53000
FINE_RATIO = 0.25      # 정밀 모드에서 페이더 움직임 반영 비율
FX_BUS = "07"          # FX1 (보통 리버브) = 믹스버스 7
FX_DEFAULT = 0.5       # 처음 켤 때 FX 보내기 양 (약 -10dB)
GAIN_MIN_DB, GAIN_MAX_DB = -12.0, 60.0          # X18 마이크 프리앰프 게인 범위
GAIN_STEP = 0.5 / (GAIN_MAX_DB - GAIN_MIN_DB)  # 노브 한 칸 = 0.5 dB


def gain_db(v):
    return GAIN_MIN_DB + v * (GAIN_MAX_DB - GAIN_MIN_DB)


TRIM_MIN_DB, TRIM_MAX_DB = -18.0, 18.0          # AUX·FX 리턴 게인(트림) 범위
TRIM_STEP = 0.5 / (TRIM_MAX_DB - TRIM_MIN_DB)  # 노브 한 칸 = 0.5 dB


def trim_db(v):
    return TRIM_MIN_DB + v * (TRIM_MAX_DB - TRIM_MIN_DB)


class QLabLink:
    """같은 맥의 QLab(4·5)에 OSC 명령을 보내고, 재생·일시정지 상태를 주기적으로 확인 (창이 뒤에 있어도 됨)

    QLab 5의 새 작업공간은 암호(4자리)가 있어야 받아 준다: QLab의 Workspace Settings > Network > OSC Access"""
    NAME = "QLab"
    REPLY_PORT = 53001
    POLL = 0.4      # 초
    MAP = {NOTE_QL_PLAY: ("/go", "▶ GO"), NOTE_QL_STOPALL: ("/panic", Both("● 전체 정지", "● Stop all")),
           NOTE_QL_PREV: ("/playhead/previous", Both("◀◀ 이전 큐 선택", "◀◀ Previous cue")),
           NOTE_QL_NEXT: ("/playhead/next", Both("▶▶ 다음 큐 선택", "▶▶ Next cue"))}

    def __init__(self, host="127.0.0.1", port=QLAB_PORT, passcode="", on_playing=None):
        import socket
        import threading
        self.addr = (host, port)
        self.passcode = passcode
        self.on_playing = on_playing
        self.playing = False
        self.paused = False
        self.access = None          # None = 아직 모름, "ok", "badpass"(암호 틀림), "denied"(암호 필요)
        self.alive = True
        self.last_reply = 0.0
        self._hold = 0.0            # 버튼 직후 잠깐은 이전 상태의 답을 무시
        self._run = self._runpause = None
        self._warned = None
        self._wake = threading.Event()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)       # 보내기
        self.rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)         # 답 받기
        try:
            self.rx.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.rx.bind(("0.0.0.0", self.REPLY_PORT))
        except OSError:
            self.rx.bind(("0.0.0.0", 0))           # 53001을 다른 프로그램이 쓰면 다른 포트로
        self.rx.settimeout(0.5)
        self.rx_port = self.rx.getsockname()[1]
        self._connect()
        threading.Thread(target=self._listen, daemon=True).start()
        threading.Thread(target=self._poll, daemon=True).start()

    @property
    def replying(self):
        import time as _t
        return _t.time() - self.last_reply < 2.5

    @property
    def led_on(self):               # ■ 불: 일시정지 중일 때 켜짐
        return self.paused

    @property
    def stop_led_on(self):          # ● 불: 재생 중일 때 켜짐 (QLab이 알려 줌)
        return self.playing

    def _connect(self):
        if self.access == "badpass":
            return                  # 틀린 암호를 되풀이해 보내면 QLab이 점점 오래 막는다 → 암호를 고칠 때까지 멈춤
        if self.rx_port != self.REPLY_PORT:
            self.cmd("/udpReplyPort", self.rx_port)     # 답을 이 포트로 보내 달라고 요청
        if self.passcode:
            self.cmd("/connect", self.passcode)
        else:
            self.cmd("/connect")

    def cmd(self, address, *args):
        from pythonosc.osc_message_builder import OscMessageBuilder
        b = OscMessageBuilder(address=address)
        for a in args:
            b.add_arg(a)
        try:
            self.sock.sendto(b.build().dgram, self.addr)
        except Exception as e:
            if self.alive:
                print(tr(f"(QLab 전송 실패: {e})", f"(Sending to QLab failed: {e})"))

    def button(self, n):
        import time as _t
        if n == NOTE_QL_PAUSE:
            resume = self.paused
            self.cmd("/resume" if resume else "/pause")
            self.paused = not resume if (self.playing or resume or not self.replying) else False
            name = tr("■ 다시 재생", "■ Resume") if resume else tr("■ 일시정지", "■ Pause")
        else:
            address, name = self.MAP[n]
            self.cmd(address)
            if n in (NOTE_QL_PLAY, NOTE_QL_STOPALL):
                self.paused = False
        self._hold = _t.time() + 0.15
        self._wake.set()                          # 바로 상태를 다시 물어봄
        if self.access in ("badpass", "denied"):
            return str(name) + tr(" ⚠ QLab 암호 확인 필요", " ⚠ check the QLab passcode")
        if not self.replying:
            return str(name) + tr(" (QLab 응답 없음)", " (no answer from QLab)")
        return str(name)

    def _poll(self):
        import time as _t
        n = 0
        while self.alive:
            self.cmd("/runningOrPausedCues")
            self.cmd("/runningCues")
            n += 1
            if n % 25 == 0:                       # 약 10초마다 다시 연결(QLab을 나중에 켠 경우 대비)
                self._connect()
            if not self.replying and self.last_reply:
                self.access = None if self.access == "ok" else self.access
                self._set(False, False if self.playing else self.paused)      # QLab이 꺼지거나 응답이 없으면 불 끔
            if self._wake.wait(self.POLL):
                self._wake.clear()
                _t.sleep(0.16)

    def _listen(self):
        import json as _json
        import time as _t
        from pythonosc.osc_message import OscMessage
        while self.alive:
            try:
                data, _ = self.rx.recvfrom(65535)
                m = OscMessage(data)
                reply = _json.loads(m.params[0]) if m.params else {}
                if not isinstance(reply, dict):
                    continue
            except Exception:
                continue
            what = m.address.rsplit("/", 1)[-1]
            if what not in ("connect", "runningCues", "runningOrPausedCues"):
                continue
            status, value = reply.get("status"), reply.get("data")
            self.last_reply = _t.time()
            if what == "connect":
                if str(value).startswith("ok"):
                    self._access("ok")
                elif str(value).startswith("badpass"):
                    self._access("badpass")
                continue
            if status == "denied":
                if self.access != "badpass":
                    self._access("denied")
                continue
            if status not in (None, "ok"):
                continue
            self._access("ok")
            # 큐 목록(Cue List) 자체는 빼고, 실제 재생 중인 큐가 있는지
            cues = value or []
            some = any(isinstance(c, dict) and c.get("type") not in ("Cue List", "Cart") for c in cues) \
                if any(isinstance(c, dict) for c in cues) else bool(cues)
            if what == "runningCues":
                self._run = some
            else:
                self._runpause = some
            if None in (self._run, self._runpause) or _t.time() < self._hold:
                continue
            self._set(self._run, self._runpause and not self._run)

    def _access(self, v):
        if v == self.access:
            return
        self.access = v
        if v == self._warned:
            return
        self._warned = v
        if v == "ok":
            print(tr("QLab 연결됨 ✔", "QLab connected ✔"))
        elif v == "badpass":
            print(tr("⚠ QLab 암호가 맞지 않습니다 — QLab의 Workspace Settings > Network > OSC Access에 보이는 숫자 4자리를 왼쪽 'QLab 암호' 칸에 넣고 Enter를 누르십시오.",
                     "⚠ The QLab passcode is wrong — find the 4-digit passcode in QLab under Workspace Settings > Network > OSC Access, type it into 'QLab passcode' on the left and press Enter."))
        else:
            print(tr("⚠ QLab이 암호를 요구합니다 — QLab의 Workspace Settings > Network > OSC Access에 보이는 숫자 4자리를 왼쪽 'QLab 암호' 칸에 넣고 Enter를 누르십시오.",
                     "⚠ QLab needs a passcode — find the 4-digit passcode in QLab under Workspace Settings > Network > OSC Access, type it into 'QLab passcode' on the left and press Enter."))

    def _set(self, playing, paused):
        if (playing, paused) != (self.playing, self.paused):
            self.playing, self.paused = playing, paused
        elif (playing, paused) == getattr(self, "_told", None):
            return
        self._told = (playing, paused)
        if self.on_playing:
            try:
                self.on_playing(playing)
            except Exception:
                pass

    def close(self):
        self.alive = False
        self._wake.set()
        for sk in (self.sock, self.rx):
            try:
                sk.close()
            except Exception:
                pass


# ---------------------------------------------------------------- macOS 창 전환 안전장치
# 공연 중 사고 방지 (윈도우판 1.6.7과 같은 원칙):
#  1) 키(방향키·Space·Esc 등)는 대상 프로그램이 '실제로' 맨 앞에 온 것을 확인한 뒤에만 보낸다.
#     전환이 막히면 키를 보내지 않는다 (엉뚱한 프로그램으로 키가 들어가는 것 방지).
#  2) 발표가 전체 화면으로 떠 있는 화면(송출 화면)에는 조작용 창(X-AIR Edit·QLab·GoPause·이 프로그램)을
#     띄우지 않는다. 그 화면에 있으면 다른 화면(맥북 화면)으로 옮긴 뒤 앞으로 가져오고, 옮기지 못하면 가져오지 않는다.
MAC_BROWSERS = ("com.google.chrome", "com.apple.safari", "com.microsoft.edgemac", "com.naver.whale",
                "org.mozilla.firefox", "company.thebrowser.browser", "com.brave.browser",
                "com.operasoftware.opera", "com.vivaldi.vivaldi")
MAC_KEY_APPS = {"ppt": (("com.microsoft.powerpoint",), ("powerpoint",)),
                "keynote": (("com.apple.iwork.keynote", "com.apple.keynote"), ("keynote",)),
                "canva": (("com.canva.canvadesktop", "com.canva.canvaeditor"), ("canva",))}
CONTROL_NAMES = ("qlab", "gopause")               # 조작용 프로그램 (X-AIR Edit은 is_xair로 확인)
KEY_TARGET = "auto"         # ◀ ▶ 방향키를 받을 곳: auto · ppt · keynote · canva · web
KEY_TARGET_NAMES = {"auto": Both("맨 앞 프로그램", "Front app"), "ppt": "PowerPoint", "keynote": "Keynote",
                    "canva": "Canva", "web": Both("브라우저", "Browser")}
KVK = {"space": 49, "esc": 53, "left": 123, "right": 124, "down": 125, "up": 126, "p": 35}   # 맥 키 번호
_last_other_app = None      # 조작용 프로그램 말고 마지막으로 맨 앞에 있던 프로그램
_last_browser = None        # 마지막으로 맨 앞에 있던 브라우저
_show_warned = {}


class MacWorker:
    """창 전환과 키 보내기를 한 줄로 세워 처리한다.
    페이더 신호를 받는 쪽이 창 전환을 기다리느라 늦어지지 않고, 확인과 키 전송 사이에 다른 전환이 끼어들지 않는다."""

    def __init__(self):
        import threading
        self.cond = threading.Condition()
        self.jobs = []          # [("key"|"front", 함수)]
        threading.Thread(target=self._run, daemon=True).start()

    def key(self, fn):
        with self.cond:
            if sum(k == "key" for k, _ in self.jobs) >= 6:      # 막힌 채 쌓인 키가 나중에 한꺼번에 나가지 않게
                return False
            self.jobs.append(("key", fn))
            self.cond.notify()
        return True

    def front(self, fn):
        with self.cond:
            self.jobs = [j for j in self.jobs if j[0] != "front"] + [("front", fn)]    # 전환 요청은 마지막 것만
            self.cond.notify()

    def _run(self):
        while True:
            with self.cond:
                while not self.jobs:
                    self.cond.wait()
                _k, fn = self.jobs.pop(0)
            try:
                if IS_MAC:
                    import objc
                    with objc.autorelease_pool():
                        fn()
                else:
                    fn()
            except Exception as e:
                print(tr(f"(창 전환 오류: {type(e).__name__}: {e})", f"(Window switching error: {type(e).__name__}: {e})"))


_worker = None


def mac_worker():
    global _worker
    if _worker is None:
        _worker = MacWorker()
    return _worker


def _bid(a):
    try:
        return str(a.bundleIdentifier() or "").lower()
    except Exception:
        return ""


def _name(a):
    try:
        return str(a.localizedName() or "")
    except Exception:
        return ""


def is_xair(a, kind=None):
    """믹서 편집 앱인지: X-AIR Edit · M-AIR Edit(xair) / X32-Edit · M32-Edit(x32)"""
    import re
    n, b = _name(a).lower(), _bid(a).replace("-", "").replace("_", "")
    air = bool(re.search(r"\b[xm][\s._-]*air[\s._-]*edit", n) or "xairedit" in b or "mairedit" in b)
    x32 = bool(re.search(r"\b[xm]32[\s._-]*edit", n) or "x32edit" in b or "m32edit" in b)
    return {"xair": air, "x32": x32}.get(kind, air or x32)


def is_control(a):
    n = _name(a).lower()
    return a.processIdentifier() == os.getpid() or is_xair(a) or any(k in n for k in CONTROL_NAMES)


def mac_running():
    """화면이 있는 실행 중 프로그램들"""
    from AppKit import NSWorkspace
    return [a for a in NSWorkspace.sharedWorkspace().runningApplications() if a.activationPolicy() == 0 and not a.isTerminated()]


def mac_track_front():
    """맨 앞 프로그램을 기억해 둔다 (App이 주기적으로 호출)"""
    global _last_other_app, _last_browser
    try:
        from AppKit import NSWorkspace
        a = NSWorkspace.sharedWorkspace().frontmostApplication()
        if a is not None and not is_control(a):
            _last_other_app = a
            if _bid(a) in MAC_BROWSERS:
                _last_browser = a
    except Exception:
        pass


# ---- 손쉬운 사용 권한 (다른 프로그램에 키를 보내거나 창을 옮길 때 맥이 요구)
def ax_trusted(prompt=False):
    from ApplicationServices import AXIsProcessTrustedWithOptions, kAXTrustedCheckOptionPrompt
    return bool(AXIsProcessTrustedWithOptions({kAXTrustedCheckOptionPrompt: bool(prompt)}))


def _ax(el, attr):
    from ApplicationServices import AXUIElementCopyAttributeValue
    try:
        err, v = AXUIElementCopyAttributeValue(el, attr, None)
        return v if err == 0 else None
    except Exception:
        return None


def _ax_app(pid):
    from ApplicationServices import AXUIElementCreateApplication, AXUIElementSetMessagingTimeout
    el = AXUIElementCreateApplication(pid)
    AXUIElementSetMessagingTimeout(el, 0.5)       # 멈춘 프로그램 때문에 오래 기다리지 않게
    return el


def _ax_frame(w):
    """창의 (x, y, 너비, 높이) — 화면 왼쪽 위 기준"""
    from ApplicationServices import AXValueGetValue, kAXValueCGPointType, kAXValueCGSizeType
    try:
        _ok, p = AXValueGetValue(_ax(w, "AXPosition"), kAXValueCGPointType, None)
        _ok, z = AXValueGetValue(_ax(w, "AXSize"), kAXValueCGSizeType, None)
        return p.x, p.y, z.width, z.height
    except Exception:
        return None


def front_app():
    from AppKit import NSWorkspace
    return NSWorkspace.sharedWorkspace().frontmostApplication()


def mac_is_front(pid):
    """그 프로그램이 지금 키 입력을 받는 맨 앞 프로그램인지. 두 가지 방법으로 확인해 하나라도 다르면 False"""
    a = front_app()
    if a is None or a.processIdentifier() != pid:
        return False
    try:
        from ApplicationServices import AXUIElementCreateSystemWide, AXUIElementGetPid
        f = _ax(AXUIElementCreateSystemWide(), "AXFocusedApplication")
        if f is not None:
            err, fp = AXUIElementGetPid(f, None)
            if err == 0 and fp != pid:
                return False
    except Exception:
        pass
    return True


def mac_activate(a, wait=1.2):
    """프로그램을 맨 앞으로 가져오고, 실제로 맨 앞에 왔는지 확인 (True/False)"""
    import subprocess
    import time
    pid = a.processIdentifier()

    def settled(sec):
        end = time.monotonic() + sec
        while time.monotonic() < end:
            if mac_is_front(pid):
                time.sleep(0.12)                  # 창이 키를 받을 준비가 될 때까지
                return mac_is_front(pid)
            time.sleep(0.03)
        return False
    if mac_is_front(pid):
        return True
    url = a.bundleURL()
    if url is not None:
        subprocess.run(["/usr/bin/open", str(url.path())], stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
        if settled(wait):
            return True
    a.activateWithOptions_(3)                     # 모든 창 · 다른 프로그램보다 앞으로
    if settled(0.4):
        return True
    if ax_trusted():
        from ApplicationServices import AXUIElementSetAttributeValue
        AXUIElementSetAttributeValue(_ax_app(pid), "AXFrontmost", True)
        return settled(0.6)
    return False


# ---- 송출 화면(전체 화면 발표가 있는 화면) 피하기
def mac_displays():
    """[(번호, (x, y, 너비, 높이), 내장 화면 여부, 주 화면 여부)]"""
    import Quartz
    err, ids, n = Quartz.CGGetActiveDisplayList(16, None, None)
    out = []
    for d in list(ids or [])[:n] if err == 0 else []:
        b = Quartz.CGDisplayBounds(d)
        out.append((int(d), (b.origin.x, b.origin.y, b.size.width, b.size.height),
                    bool(Quartz.CGDisplayIsBuiltin(d)), bool(Quartz.CGDisplayIsMain(d))))
    return out


def display_of(rect, displays):
    """창이 가장 많이 걸쳐 있는 화면의 번호 (어디에도 없으면 None)"""
    best, area = None, 0
    x, y, w, h = rect
    for d, (dx, dy, dw, dh), _b, _m in displays:
        a = max(0, min(x + w, dx + dw) - max(x, dx)) * max(0, min(y + h, dy + dh) - max(y, dy))
        if a > area:
            best, area = d, a
    return best


def show_displays(windows, displays, show_pids):
    """발표 프로그램의 창이 화면 전체를 꼭 채우고 있는 화면들. windows = [(pid, 층, (x, y, 너비, 높이))]"""
    out = set()
    for pid, layer, (x, y, w, h) in windows:
        if pid not in show_pids or layer < 0:
            continue
        for d, (dx, dy, dw, dh), _b, _m in displays:
            if abs(x - dx) <= 2 and abs(y - dy) <= 2 and abs(w - dw) <= 2 and abs(h - dh) <= 2:
                out.add(d)
    return out


def pick_safe(displays, shows):
    """조작 창을 둘 화면: 송출 화면이 아닌 것 중 맥북 화면, 주 화면 순. 없으면 None"""
    rest = [d for d in displays if d[0] not in shows]
    rest.sort(key=lambda d: (not d[2], not d[3]))
    return rest[0] if rest else None


def mac_windows(all_spaces=False):
    """[(pid, 층, (x, y, 너비, 높이))]  (창 이름은 읽지 않으므로 화면 기록 권한이 필요 없음)"""
    import Quartz
    opt = (Quartz.kCGWindowListOptionAll if all_spaces else Quartz.kCGWindowListOptionOnScreenOnly) \
        | Quartz.kCGWindowListExcludeDesktopElements
    out = []
    for w in Quartz.CGWindowListCopyWindowInfo(opt, Quartz.kCGNullWindowID) or []:
        b = w.get("kCGWindowBounds") or {}
        if float(w.get("kCGWindowAlpha", 1)) <= 0.05:
            continue
        out.append((int(w.get("kCGWindowOwnerPID", 0)), int(w.get("kCGWindowLayer", 0)),
                    (float(b.get("X", 0)), float(b.get("Y", 0)), float(b.get("Width", 0)), float(b.get("Height", 0)))))
    return out


def mac_shows():
    """(송출 화면 번호들, 화면 목록)"""
    displays = mac_displays()
    pids = set()
    for a in mac_running():
        n, b = _name(a).lower(), _bid(a)
        if b in MAC_BROWSERS or any(b in ids or any(k in n for k in names) for ids, names in MAC_KEY_APPS.values()):
            pids.add(a.processIdentifier())
    return show_displays(mac_windows(), displays, pids), displays


def warn_once(key, text):
    if key not in _show_warned:
        _show_warned[key] = True
        print(text)


def warn_one_display():
    warn_once("one", tr("⚠ 발표와 같은 화면에 조작 창이 뜰 수 있습니다 (화면이 1개). "
                        "공연 때는 송출용 화면을 따로 연결하십시오.",
                        "⚠ With only one display, control windows may appear on the same screen as your slide show. "
                        "For a show, connect a separate display for the audience."))


def mac_keep_off_show(a):
    """조작용 프로그램의 창이 송출 화면에 있으면 다른 화면으로 옮김.
    True = 앞으로 가져와도 됨 / False = 송출 화면을 가릴 수 있어 가져오지 않음"""
    shows, displays = mac_shows()
    if not shows:
        return True
    pid = a.processIdentifier()

    def on_show():
        return [r for p, layer, r in mac_windows(all_spaces=True)
                if p == pid and layer == 0 and r[2] > 200 and r[3] > 120 and display_of(r, displays) in shows]
    if not on_show():
        return True
    safe = pick_safe(displays, shows)
    if safe is None:
        warn_one_display()
        return True
    if ax_trusted():
        from ApplicationServices import (AXUIElementSetAttributeValue, AXValueCreate, kAXValueCGPointType, kAXValueCGSizeType)
        from Quartz import CGPoint, CGSize
        import time
        _d, (sx, sy, sw, sh), _b, _m = safe
        for w in _ax(_ax_app(pid), "AXWindows") or []:
            f = _ax_frame(w)
            if f is None or display_of(f, displays) not in shows:
                continue
            if _ax(w, "AXFullScreen"):
                continue
            nw, nh = min(f[2], sw - 40), min(f[3], sh - 90)
            AXUIElementSetAttributeValue(w, "AXPosition", AXValueCreate(kAXValueCGPointType, CGPoint(sx + 20, sy + 45)))
            if (nw, nh) != (f[2], f[3]):
                AXUIElementSetAttributeValue(w, "AXSize", AXValueCreate(kAXValueCGSizeType, CGSize(nw, nh)))
        time.sleep(0.15)
        if not on_show():
            print(tr(f"(송출 화면에 있던 {_name(a)} 창을 다른 화면으로 옮겼습니다)", f"(Moved the {_name(a)} window off the audience screen)"))
            return True
    warn_once(("stay", pid), tr(f"⚠ {_name(a)} 창이 송출 화면에 있어 앞으로 가져오지 않았습니다 — 그 창을 맥북 화면으로 옮겨 주십시오",
                                f"⚠ The {_name(a)} window is on the audience screen, so it was not brought forward — move it to the laptop screen"))
    return False


def mac_bring_control(a):
    """조작용 프로그램을 (송출 화면 밖에서) 맨 앞으로"""
    return mac_is_front(a.processIdentifier()) or (mac_keep_off_show(a) and mac_activate(a))


def mac_find_app(test):
    for a in mac_running():
        if test(a):
            return a
    return None


def mac_find_qlab():
    return mac_find_app(lambda a: _name(a).lower().startswith("qlab") or _bid(a).startswith("com.figure53.qlab"))


# ---- 키 보내기
def mac_send_key(pid, code):
    """pid 프로그램이 맨 앞인 것을 다시 확인하고 키 한 번 (확인 실패 시 보내지 않고 False)"""
    import time
    import Quartz
    if not mac_is_front(pid):
        return False
    flags = 0x800000 | 0x200000 if code in (123, 124, 125, 126) else 0     # 실제 방향키와 같은 표시(fn·숫자패드)
    for down in (True, False):
        ev = Quartz.CGEventCreateKeyboardEvent(None, code, down)
        Quartz.CGEventSetFlags(ev, flags)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, ev)
        time.sleep(0.03)
    return True


def _mac_find(kind):
    """실행 중인 프로그램 중 kind(ppt·keynote·canva·web)에 해당하는 것"""
    if kind in MAC_KEY_APPS:
        ids, names = MAC_KEY_APPS[kind]
        a = mac_find_app(lambda x: _bid(x) in ids or any(n in _name(x).lower() for n in names))
        if a is not None or kind != "canva":
            return a                   # Canva 앱이 없으면 브라우저의 Canva로
    if _last_browser is not None and not _last_browser.isTerminated():
        return _last_browser
    return mac_find_app(lambda x: _bid(x) in MAC_BROWSERS)


def mac_raise_presenter(pid):
    """그 프로그램의 창 중 '발표자 도구(발표자 보기)' 창을 맨 위로. 없으면 전체 화면 발표 창. 찾으면 창 이름."""
    from ApplicationServices import AXUIElementPerformAction, AXUIElementSetAttributeValue
    app = _ax_app(pid)
    wins = [(w, str(_ax(w, "AXTitle") or "")) for w in _ax(app, "AXWindows") or []]
    pick = [w for w in wins if any(k in w[1].lower() for k in ("발표자", "presenter"))]
    label = tr(" 발표자 도구", " presenter view") if pick else ""
    if not pick:
        pick = [w for w in wins if _ax(w[0], "AXFullScreen")]
    if not pick:
        return ""
    w, _title = pick[0]
    if not _ax(w, "AXMain"):
        AXUIElementSetAttributeValue(w, "AXMain", True)
        AXUIElementPerformAction(w, "AXRaise")
        import time
        time.sleep(0.12)
    return label


def send_arrow_key(right):
    """키보드 좌/우 방향키를 한 번 누른 것처럼 보낸다. (MacWorker 안에서 실행)
    → 받은 프로그램 이름 / 권한이 없으면 False / 못 찾으면 '' / 맨 앞으로 못 가져오면 '!' (이때는 보내지 않음)"""
    if not IS_MAC:
        return False
    if not ax_trusted(prompt=not Bridge._key_warned):
        return False
    a = front_app()
    if KEY_TARGET == "auto":
        if a is None or is_control(a):            # 조작용 프로그램이 앞에 있으면 직전에 쓰던 프로그램으로
            a = _last_other_app if _last_other_app is not None and not _last_other_app.isTerminated() else None
    else:
        a = _mac_find(KEY_TARGET)
    if a is None:
        return ""
    pid, label = a.processIdentifier(), ""
    if not mac_activate(a):
        return "!"
    if KEY_TARGET != "auto":
        label = mac_raise_presenter(pid)
    if not mac_send_key(pid, KVK["right" if right else "left"]):
        return "!"
    return _name(a) + label


class SysVolume:
    """맥 자체 볼륨 올리기/내리기"""
    STEP = 6   # 맥 키보드 볼륨 한 칸과 비슷한 크기 (%)

    def __init__(self):
        import threading
        self._pending = 0
        self._lock = threading.Lock()
        self._busy = False
        self.level = None

    def nudge(self, direction, on_done=None):
        import threading
        with self._lock:
            self._pending += direction
            if self._busy:
                return
            self._busy = True
        threading.Thread(target=self._run, args=(on_done,), daemon=True).start()

    def _run(self, on_done):
        while True:
            with self._lock:
                d, self._pending = self._pending, 0
                if d == 0:
                    self._busy = False
                    return
            try:
                self._apply(d)
            except Exception as e:
                print(tr(f"컴퓨터 볼륨 조절 실패: {e}", f"Could not change the computer volume: {e}"))
            if on_done:
                on_done(self.level)

    def _osa(self, script):
        import subprocess
        r = subprocess.run(["/usr/bin/osascript", "-e", script],
                           capture_output=True, text=True, timeout=5)
        if r.returncode != 0:
            raise RuntimeError((r.stderr or "").strip() or tr("osascript 오류", "osascript error"))
        out = (r.stdout or "").strip()
        try:
            return int(float(out))
        except ValueError:          # HDMI·일부 오디오 장치는 맥에서 볼륨을 못 바꾼다 ("missing value")
            raise RuntimeError(tr("지금 소리가 나가는 장치는 맥에서 볼륨을 바꿀 수 없습니다", "macOS can't change the volume of the current output device"))

    def _apply(self, d):
        # 권한 설정이 필요 없는 방식. 볼륨 표시 화면은 앱이 직접 띄운다 (VolumeHUD)
        self.level = self._osa(
            "set v to (output volume of (get volume settings)) + (%d)\n"
            "if v > 100 then set v to 100\n"
            "if v < 0 then set v to 0\n"
            "set volume output volume v\n"
            "%s"
            "return v" % (d * self.STEP, "set volume without output muted\n" if d > 0 else ""))


class Bridge:
    """페이더 1~5 = 현재 뱅크 채널, 6 = AUX, 7 = FX1 리턴, 8 = Main LR (6~8 고정)."""
    CH_STRIPS = 5                                   # 채널을 맡는 스트립 수 (0~4)
    # 고정 스트립: AUX(스테레오 Aux 입력), FX1 리턴(리버브), Main LR — set_model에서 기종에 맞게 정함
    on_model = None         # 기종이 정해지면 화면에 알려 줌 (App이 넣음)

    def set_model(self, m):
        self.m, self.BANKS = m, m.banks
        self.FIXED = {5: ("AUX", "/rtn/aux/mix", m.aux_solo), 6: ("FX1", "/rtn/1/mix", m.fx_solo), 7: ("Main LR", "/lr/mix", None)}
        self.bank = min(self.bank, len(m.banks) - 1)
        if self.on_model:
            self.on_model(m)

    def __init__(self, osc, midi_out):
        self.osc = osc
        self.out = midi_out
        self.bank = 0
        self.set_model(getattr(osc, "model", XAIR))
        self.mute = [False] * MAX_CH          # True = 뮤트됨
        self.solo = [False] * MAX_CH
        self.gain = [None] * MAX_CH           # 0~1 (None = 아직 모름)
        self.lr_mute = False
        self.lr_bal = 0.5
        self.fx_level = [None] * MAX_CH       # FX1 보내기 양 (0 = 꺼짐)
        self.fx_saved = [FX_DEFAULT] * MAX_CH
        self.fx_rtn_on = True                 # FX1 리턴(리버브 전체) 켜짐
        self.fx_snapshot = []                 # 전체 끌 때 켜져 있던 채널 기억
        # AUX · FX1 리턴 (고정 스트립 6·7)
        self.aux_fader = None
        self.aux_mute = False
        self.aux_bal = 0.5
        self.aux_trim = None      # AUX(MR) 게인(트림) 0~1
        self.fxr_trim = None      # FX1(Effect) 리턴 게인(트림) 0~1
        self.aux_solo = False
        self.aux_fx = None                    # AUX → FX1(리버브) 보내기 양
        self.aux_fx_saved = FX_DEFAULT
        self.fxr_fader = None
        self.fxr_bal = 0.5
        self.fxr_solo = False
        # 튐 방지(소프트 테이크오버)
        self.fader = [None] * MAX_CH          # 믹서의 실제 페이더 값
        self.lr_fader = None
        self.phys = [None] * 8                # SMC-Mixer 페이더의 실제 손 위치
        self.picked = [True] * 8              # True = 페이더가 실제 값을 잡아서 따라가는 중
        self.waiting = set()
        self.fine = False                     # 정밀 모드 (페이더 움직임 1/4만 반영)
        self.qlab = None                      # QLabLink (연동 켜졌을 때)
        self.ready = False                    # 믹서의 현재 상태를 읽은 뒤에 True (그 전에는 페이더를 반영하지 않음)
        self.want_front = None                # "qlab" / "mixer" / "app": 화면 자동 전환용 (마지막 요청)
        self.front_seq = 0                    # 조작할 때마다 1씩 증가 → 화면이 다른 데 가 있으면 다시 가져옴

    def sync(self):
        """믹서의 현재 뮤트·솔로·게인 상태를 읽어 옴"""
        self.ready = False
        try:
            self._sync()
        finally:
            self.ready = True

    def _sync(self):
        if not hasattr(self.osc, "query"):
            return
        print(tr("믹서 현재 상태 읽는 중...", "Reading the current state of the mixer..."))
        if hasattr(self.osc, "probe"):
            if self.osc.probe():
                print(tr("실제 믹서 응답 확인 ✔", "Mixer is answering ✔") + f" ({self.osc.name})")
            elif self.osc.fake:
                print(tr("실제 믹서 응답 없음 → 가상 믹서만으로 동작합니다", "No answer from a real mixer → running with the virtual mixer only"))
            else:
                print(tr("⚠ 실제 믹서 응답 없음 — 랜선·Wi-Fi 연결을 확인하십시오. "
                      "(믹서 없이 시험하려면 '페이더 화면'을 켜십시오)", "⚠ No answer from the mixer — check the cable or Wi-Fi connection. "
                      "(To try the app without a mixer, turn on 'Fader view')"))
                return
            self.set_model(self.osc.model)
        total, got = self.m.n, 0
        for c in range(1, total + 1):
            v = self.osc.query(f"/ch/{c:02d}/mix/on")
            if v is not None:
                self.mute[c - 1] = (int(v) == 0)
                got += 1
            v = self.osc.query(f"/-stat/solosw/{c:02d}")
            if v is not None:
                self.solo[c - 1] = (int(v) == 1)
            v = self.osc.query(f"/headamp/{c:02d}/gain")
            if v is not None:
                self.gain[c - 1] = float(v)
            v = self.osc.query(f"/ch/{c:02d}/mix/fader")
            if v is not None:
                self.fader[c - 1] = float(v)
            v = self.osc.query(f"/ch/{c:02d}/mix/{FX_BUS}/level")
            if v is not None:
                self.fx_level[c - 1] = float(v)
                if float(v) > 0:
                    self.fx_saved[c - 1] = float(v)
        v = self.osc.query("/rtn/1/mix/on")
        if v is not None:
            self.fx_rtn_on = int(v) == 1
        v = self.osc.query("/lr/mix/on")
        if v is not None:
            self.lr_mute = (int(v) == 0)
        v = self.osc.query("/lr/mix/pan")
        if v is not None:
            self.lr_bal = float(v)
        v = self.osc.query("/lr/mix/fader")
        if v is not None:
            self.lr_fader = float(v)
        for attr, addr, conv in (("aux_fader", "/rtn/aux/mix/fader", float), ("aux_bal", "/rtn/aux/mix/pan", float),
                                 ("aux_fx", f"/rtn/aux/mix/{FX_BUS}/level", float),
                                 ("fxr_fader", "/rtn/1/mix/fader", float), ("fxr_bal", "/rtn/1/mix/pan", float)):
            v = self.osc.query(addr)
            if v is not None:
                setattr(self, attr, conv(v))
        v = self.osc.query(self.m.aux_gain[0])
        if v is not None:
            self.aux_trim = float(v)
        v = self.osc.query("/rtn/aux/mix/on")
        if v is not None:
            self.aux_mute = int(v) == 0
        for attr, n in (("aux_solo", self.m.aux_solo), ("fxr_solo", self.m.fx_solo)):
            v = self.osc.query(f"/-stat/solosw/{n}")
            if v is not None:
                setattr(self, attr, int(v) == 1)
        if self.aux_fx:
            self.aux_fx_saved = self.aux_fx
        self.arm_takeover()
        if got:
            print(tr(f"믹서 상태 동기화 완료 ({got}/{total} 채널)", f"Mixer state synced: complete ({got}/{total} channels)"))
            if not getattr(self.osc, "fx_ok", True):
                print(self.NO_FX)
        else:
            print(tr("⚠ 믹서 응답 없음 — IP와 Wi-Fi 연결을 확인하십시오.", "⚠ No answer from the mixer — check the IP and the Wi-Fi connection."))

    def ch(self, strip):
        """스트립(0~4) -> 채널 번호(1~16, X32는 1~32). 고정 스트립(5~7)이거나 해당 없으면 None."""
        if strip >= self.CH_STRIPS:
            return None
        first, last = self.BANKS[self.bank]
        c = first + strip
        return c if c <= last else None

    last_line = ""

    def send(self, addr, value, quiet=False):
        self.osc.send_message(addr, value)
        line = f"  -> {self.osc.shown(addr) if hasattr(self.osc, 'shown') else addr} {value}"
        if quiet:
            self.last_line = line      # 화면 상태줄에만 표시 (기록칸 부담 줄임)
        else:
            print(line)

    TAKE_TOL = 0.016   # SMC-Mixer 페이더 한 칸(약 128~256/16383) 이내면 "위치 맞음"

    def target(self, strip):
        """스트립이 조작하는 믹서 페이더의 실제 값 (모르면 None)"""
        if strip == 7:
            return self.lr_fader
        if strip == 6:
            return self.fxr_fader
        if strip == 5:
            return self.aux_fader
        c = self.ch(strip)
        return self.fader[c - 1] if c else None

    def set_target(self, strip, val):
        """스트립이 조작하는 믹서 페이더 값을 기억하고 믹서로 보냄"""
        if strip in self.FIXED:
            setattr(self, {5: "aux_fader", 6: "fxr_fader", 7: "lr_fader"}[strip], val)
            self.send(self.FIXED[strip][1] + "/fader", val, quiet=True)
            return True
        c = self.ch(strip)
        if c:
            self.fader[c - 1] = val
            self.send(f"/ch/{c:02d}/mix/fader", val, quiet=True)
            return True
        return False

    def strip_name(self, strip):
        return self.FIXED[strip][0] if strip in self.FIXED else f"CH{self.ch(strip)}"

    def arm_takeover(self, strips=range(8)):
        """페이더 위치가 실제 값과 다르면, 실제 값 위치를 지날 때까지 반영하지 않음"""
        for st in strips:
            t, p = self.target(st), self.phys[st]
            self.picked[st] = t is None or (p is not None and abs(p - t) <= self.TAKE_TOL)
        self.waiting.clear()
        self.send_fader_feedback(strips)

    FEEDBACK = True    # 노브 아래 LED: 본체가 '실제 볼륨 값'을 받아 페이더 위치와 다르면 깜박임 (LED 테스트 11단계로 확인)
    FB_MIN_GAP = 0.04  # 같은 페이더에 값을 돌려보내는 최소 간격(초) — 블루투스 부담 줄임

    def _fb_pitch(self, st):
        t = self.target(st)
        if t is None:
            return None
        return max(-8192, min(8191, int(round(t * 16383)) - 8192))

    def send_fader_feedback(self, strips=range(8), force=True):
        """SMC-Mixer에 실제 볼륨 위치를 알려 줌 → 페이더가 어긋난 채널은 노브 아래 불이 깜박임"""
        if not self.out or not self.FEEDBACK:
            return
        import time as _t
        if not hasattr(self, "_fb_sent"):
            self._fb_sent, self._fb_time = [None] * 8, [0.0] * 8
        now = _t.monotonic()
        for st in strips:
            pitch = self._fb_pitch(st)
            if pitch is None or (not force and pitch == self._fb_sent[st]):
                continue
            if not force and now - self._fb_time[st] < self.FB_MIN_GAP:
                continue                      # 너무 잦으면 건너뜀 — sync_fader_leds가 곧 마지막 값을 보냄
            try:
                self.out.send(mido.Message("pitchwheel", channel=st, pitch=pitch))
                if st == 7:                   # Main 페이더는 본체에 따라 9번째 채널로 받기도 함
                    self.out.send(mido.Message("pitchwheel", channel=8, pitch=pitch))
                self._fb_sent[st], self._fb_time[st] = pitch, now
            except Exception:
                pass

    def sync_fader_leds(self):
        """실제 볼륨이 바뀐 채널만 본체에 다시 알려 줌 (App이 0.1초마다 호출)"""
        self.send_fader_feedback(range(8), force=False)

    def on_fader(self, strip, val):
        """튐 방지를 거쳐 페이더 값 반영"""
        prev, self.phys[strip] = self.phys[strip], val
        if not self.ready:
            self.last_line = tr("  믹서 상태를 읽는 중 — 잠시 뒤부터 따라갑니다", "  Reading the mixer — the faders will follow in a moment")
            return
        t = self.target(strip)
        if not self.picked[strip] and t is not None:
            crossed = prev is not None and (prev - t) * (val - t) <= 0
            if abs(val - t) <= self.TAKE_TOL or crossed:
                self.picked[strip] = True
                self.waiting.discard(strip)
                self.last_line = tr(f"  {self.strip_name(strip)} 연결됨", f"  {self.strip_name(strip)} connected")
                print(tr(f"✔ {self.strip_name(strip)} 페이더 위치 맞음 — 이제 따라갑니다", f"✔ {self.strip_name(strip)} fader matched — it now follows your hand"))
                return      # 연결되는 순간엔 실제 값을 그대로 유지 (튐 없음), 다음 움직임부터 따라감
            else:
                way = tr("올려", "up") if val < t else tr("내려", "down")
                self.last_line = tr(f"  {self.strip_name(strip)}: 페이더를 {way} 실제 위치({fader_db(t)} dB)에 맞추십시오", f"  {self.strip_name(strip)}: move the fader {way} to the actual level ({fader_db(t)} dB)")
                if strip not in self.waiting:
                    self.waiting.add(strip)
                    print(tr(f"⏸ {self.strip_name(strip)} 튐 방지 대기 — 페이더를 {way} 실제 위치에 맞추면 따라갑니다", f"⏸ {self.strip_name(strip)} on hold to prevent a jump — move the fader {way} to the actual level to pick it up"))
                return
        if self.fine and prev is not None and t is not None:
            # 정밀 모드: 움직인 거리의 1/4만 반영 (상대 조정)
            val = round(min(1.0, max(0.0, t + (val - prev) * FINE_RATIO)), 4)
        self.set_target(strip, val)
        if self.fine:
            self.last_line = tr(f"  [정밀] {self.strip_name(strip)} {fader_db(val)} dB", f"  [Fine] {self.strip_name(strip)} {fader_db(val)} dB")
        self.send_fader_feedback([strip], force=False)   # DAW처럼 "반영됨"을 돌려보냄 (LED 일치 표시)

    def led(self, note, on):
        if self.out:
            try:
                self.out.send(mido.Message("note_on", note=note, velocity=127 if on else 0))
            except Exception:
                pass

    def toggle_fine(self):
        self.fine = not self.fine
        if self.fine:
            print(tr(f"🎚 정밀 모드 켜짐 — 페이더 움직임의 1/{int(1 / FINE_RATIO)}만 반영합니다", f"🎚 Fine mode turned on — faders move at 1/{int(1 / FINE_RATIO)} of the distance"))
        else:
            # 정밀 모드 동안 물리 위치와 실제 값이 벌어졌으므로 튐 방지를 다시 걸어 줌
            self.arm_takeover()
            print(tr("🎚 정밀 모드 꺼짐 — 위치가 다른 페이더는 튐 방지 후 다시 연결됩니다", "🎚 Fine mode off — faders that no longer match will wait until you meet the actual level"))

    UNITY = 0.75   # 페이더 0 dB 위치

    def reset_fader(self, strip):
        """네모 버튼: 물리 페이더 위치와 상관없이 그 채널 볼륨을 0 dB로 바로 설정"""
        if not self.set_target(strip, self.UNITY):
            return
        p = self.phys[strip]
        self.picked[strip] = p is not None and abs(p - self.UNITY) <= self.TAKE_TOL
        self.waiting.discard(strip)
        print(tr(f"↺ {self.strip_name(strip)} 볼륨 0 dB로 설정 — 물리 페이더와 분리됨 (0 dB 위치까지 움직이면 다시 따라감)", f"↺ {self.strip_name(strip)} level set to 0 dB — released from the physical fader (move it through 0 dB to pick it up again)"))
        self.send_fader_feedback([strip])

    def set_bank(self, b):
        self.bank = max(0, min(len(self.BANKS) - 1, b))
        first, last = self.BANKS[self.bank]
        chs = f"CH{first}~{last}" if first != last else f"CH{first}"
        print(tr(f"[뱅크 {self.bank + 1}] 1~5번 = {chs} · 6번 = AUX · 7번 = FX1 · 8번 = Main LR", f"[Bank {self.bank + 1}] 1-5 = {chs} · 6 = AUX · 7 = FX1 · 8 = Main LR"))
        self.arm_takeover(range(self.CH_STRIPS))
        self.refresh_leds()

    def refresh_leds(self):
        if not self.out:
            return
        V = lambda b: 127 if b else 0
        for s in range(self.CH_STRIPS):
            c = self.ch(s)
            self.out.send(mido.Message("note_on", note=16 + s, velocity=V(c and self.mute[c - 1])))
            self.out.send(mido.Message("note_on", note=8 + s, velocity=V(c and self.solo[c - 1])))
        # 6 = AUX, 7 = FX1 리턴, 8 = Main LR
        self.out.send(mido.Message("note_on", note=21, velocity=V(self.aux_mute)))
        self.out.send(mido.Message("note_on", note=22, velocity=V(not self.fx_rtn_on)))
        self.out.send(mido.Message("note_on", note=23, velocity=V(self.lr_mute)))
        self.out.send(mido.Message("note_on", note=13, velocity=V(self.aux_solo)))
        self.out.send(mido.Message("note_on", note=14, velocity=V(self.fxr_solo)))
        self.out.send(mido.Message("note_on", note=15, velocity=0))
        # R 버튼: FX1 보내기가 켜진 채널 / 6번 AUX의 FX1 보내기 / 8번은 FX1 리턴(리버브 전체)
        for s in range(self.CH_STRIPS):
            c = self.ch(s)
            self.out.send(mido.Message("note_on", note=s, velocity=V(c and self.fx_level[c - 1])))
        self.out.send(mido.Message("note_on", note=5, velocity=V(self.aux_fx)))
        self.out.send(mido.Message("note_on", note=6, velocity=0))
        self.out.send(mido.Message("note_on", note=7, velocity=V(self.fx_rtn_on)))
        # 하단 네모(Select) 버튼: 8번(Main LR)만 항상 켜서 메인 채널 표시
        # 하단 네모: 채널 1~5는 누를 때만, 6(AUX)·7(FX1)·8(Main LR)은 고정 채널 표시로 항상 켬
        for s in range(8):
            self.out.send(mido.Message("note_on", note=24 + s, velocity=127 if s >= self.CH_STRIPS else 0))
        self.out.send(mido.Message("note_on", note=NOTE_QL_PAUSE,
                                   velocity=127 if (self.qlab and self.qlab.led_on) else 0))
        self.out.send(mido.Message("note_on", note=NOTE_QL_STOPALL,
                                   velocity=127 if (self.qlab and self.qlab.stop_led_on) else 0))

    NO_FX = Both("[안내] 이 X32의 FX1은 버스로 연결돼 있지 않아 R 버튼(리버브 보내기)은 쓰지 않습니다 (X32의 FX1 입력을 MIX 13 같은 버스로 고르면 됩니다)",
                 "[Info] FX1 on this X32 is not fed by a mix bus, so the R buttons (reverb send) are not used (choose a bus such as MIX 13 as the FX1 input)")

    def toggle_fx(self, n):
        """R 버튼: 채널의 FX1(리버브) 보내기 켜기/끄기, 8번 = FX1 리턴 전체 켜기/끄기"""
        if n < 6 and not getattr(self.osc, "fx_ok", True):
            self.last_line = "  " + str(self.NO_FX)
            print(self.NO_FX)
            self.refresh_leds()
            return
        if n == 7:
            self.fx_rtn_on = not self.fx_rtn_on
            if not self.fx_rtn_on:
                # 전체 끄기: 켜져 있던 채널을 기억하고 모두 끔
                self.fx_snapshot = [c for c in range(1, self.m.n + 1)
                                    if self.fx_level[c - 1] and self.fx_level[c - 1] > 0]
                for c in self.fx_snapshot:
                    self.fx_saved[c - 1] = self.fx_level[c - 1]
                    self.fx_level[c - 1] = 0.0
                    self.osc.send_message(f"/ch/{c:02d}/mix/{FX_BUS}/level", 0.0)
                self.send("/rtn/1/mix/on", 0)
                names = ", ".join(f"CH{c}" for c in self.fx_snapshot) or tr("없음", "none")
                print(tr(f"FX1(리버브) 전체 꺼짐 — 꺼진 채널: {names}", f"FX1 (reverb) off for everything — channels switched off: {names}"))
            else:
                # 전체 켜기: 기억해 둔 채널만 원래 양으로 다시 켬
                self.send("/rtn/1/mix/on", 1)
                for c in getattr(self, "fx_snapshot", []):
                    lv = self.fx_saved[c - 1] or FX_DEFAULT
                    self.fx_level[c - 1] = lv
                    self.osc.send_message(f"/ch/{c:02d}/mix/{FX_BUS}/level", round(lv, 4))
                names = ", ".join(f"CH{c}" for c in getattr(self, "fx_snapshot", [])) or tr("없음", "none")
                print(tr(f"FX1(리버브) 전체 켜짐 — 다시 켠 채널: {names}", f"FX1 (reverb) back on — channels switched on again: {names}"))
                self.fx_snapshot = []
            self.refresh_leds()
            return
        if n == 6:
            print(tr("7번(FX1 리턴)의 R은 기능이 없습니다 — 리버브 전체는 8번 R, FX1 뮤트는 7번 M", "R on strip 7 (FX1 return) does nothing — use R on strip 8 for all reverb, M on strip 7 to mute FX1"))
            self.refresh_leds()
            return
        if n == 5:
            lv = self.aux_fx
            if lv is None and hasattr(self.osc, "query"):
                v = self.osc.query(f"/rtn/aux/mix/{FX_BUS}/level")
                lv = float(v) if v is not None else 0.0
            if lv and lv > 0:
                self.aux_fx_saved = lv
                new = 0.0
            else:
                new = self.aux_fx_saved or FX_DEFAULT
            self.aux_fx = new
            self.send(f"/rtn/aux/mix/{FX_BUS}/level", round(new, 4))
            if new > 0 and not self.fx_rtn_on:
                self.fx_rtn_on = True
                self.fx_snapshot = []
                self.send("/rtn/1/mix/on", 1)
                print(tr("FX1(리버브) 전체도 함께 켰습니다", "The FX1 (reverb) return was switched on too"))
            print(tr(f"AUX FX1(리버브) 보내기 {'켜짐' if new > 0 else '꺼짐'}", f"AUX FX1 (reverb) send {'turned on' if new > 0 else 'off'}"))
            self.refresh_leds()
            return
        c = self.ch(n)
        if not c:
            return
        lv = self.fx_level[c - 1]
        if lv is None and hasattr(self.osc, "query"):
            v = self.osc.query(f"/ch/{c:02d}/mix/{FX_BUS}/level")
            lv = float(v) if v is not None else 0.0
        if lv and lv > 0:
            self.fx_saved[c - 1] = lv
            new = 0.0
        else:
            new = self.fx_saved[c - 1] or FX_DEFAULT
        self.fx_level[c - 1] = new
        self.send(f"/ch/{c:02d}/mix/{FX_BUS}/level", round(new, 4))
        if new > 0 and not self.fx_rtn_on:
            # 전체가 꺼진 상태에서 채널 R을 켜면, 소리가 나도록 전체(리턴)도 함께 켬
            self.fx_rtn_on = True
            self.fx_snapshot = []
            self.send("/rtn/1/mix/on", 1)
            print(tr("FX1(리버브) 전체도 함께 켰습니다", "The FX1 (reverb) return was switched on too"))
        print(tr(f"CH{c} FX1(리버브) 보내기 {'켜짐' if new > 0 else '꺼짐'}", f"CH{c} FX1 (reverb) send {'turned on' if new > 0 else 'off'}"))
        self.refresh_leds()

    MIXER_NOTES = set(range(0, 32)) | {46, 47, 48, 49}

    def handle(self, msg):
        # 믹서 조작(페이더·노브·채널 버튼·뱅크) → 믹서 화면을 앞으로
        if msg.type in ("pitchwheel", "control_change") or \
                (msg.type == "note_on" and msg.velocity > 0 and msg.note in self.MIXER_NOTES):
            self.want_front = "mixer"
            self.front_seq += 1
        # 뱅크 이동 버튼 → 이 프로그램(MIDI MIXER) 화면을 앞으로 (어떤 뱅크인지 보이도록)
        if msg.type == "note_on" and msg.velocity > 0 and msg.note in (46, 47, 48, 49):
            self.want_front = "app"
        # 페이더: 채널별 pitchwheel (-8192~8191)
        if msg.type == "pitchwheel":
            val = round((msg.pitch + 8192) / 16383, 4)
            if msg.channel in (7, 8):
                self.on_fader(7, val)
            elif msg.channel < 7:
                self.on_fader(msg.channel, val)

        # 노브: 상대값 CC (1~63 시계방향, 65~127 반시계)
        elif msg.type == "control_change" and msg.control in CC_VPOT:
            s = msg.control - 16
            step = msg.value if msg.value < 64 else -(msg.value - 64)
            if s == 5:
                # AUX: XR18·MR18은 아날로그 입력 17·18의 게인, X32는 AUX IN 1·2의 트림. 한 칸 0.5 dB
                trim = self.m is X32
                if self.aux_trim is None and hasattr(self.osc, "query"):
                    v = self.osc.query(self.m.aux_gain[0])
                    if v is not None:
                        self.aux_trim = float(v)
                if self.aux_trim is None:
                    print(tr("AUX(MR) 현재 게인을 읽지 못해 건너뜁니다 (믹서 연결 확인)", "Skipped: could not read the current AUX gain (check the mixer connection)"))
                    return
                g = round(min(1.0, max(0.0, self.aux_trim + step * (TRIM_STEP if trim else GAIN_STEP))), 4)
                self.aux_trim = g
                for a in self.m.aux_gain:             # 스테레오 오른쪽도 같이
                    self.osc.send_message(a, g)
                db = (trim_db if trim else gain_db)(g)
                self.last_line = tr(f"  -> AUX(MR) 게인 {db:+.1f} dB", f"  -> AUX gain {db:+.1f} dB")
            elif s in (6, 7):
                # FX1(Effect) · Main LR: 입력 게인이 없어 볼륨(페이더)을 한 칸 0.5 dB씩 조절
                cur = self.target(s)
                cur = 0.75 if cur is None else cur
                db = -90.0 if cur <= 0 else (cur * 40 - 30 if cur >= 0.5 else cur * 80 - 50 if cur >= 0.25
                                               else cur * 160 - 70 if cur >= 0.0625 else cur * 480 - 90)
                db = max(-90.0, min(10.0, db + step * 0.5))
                val = round(max(0.0, min(1.0, db_to_fader(db))), 4)
                self.set_target(s, val)
                p = self.phys[s]
                self.picked[s] = p is not None and abs(p - val) <= self.TAKE_TOL   # 물리 페이더가 튀지 않게
                self.send_fader_feedback([s])
                self.last_line = f"  -> {self.FIXED[s][0]} {fader_db(val)} dB"
            else:
                c = self.ch(s)
                if not c:
                    return
                ha = getattr(self.osc, "real", None) if getattr(self.osc, "real_ok", None) else None
                if hasattr(ha, "check_ha") and ha.check_ha(c):
                    self.gain[c - 1] = None           # 믹서에서 입력 연결이 바뀜 → 새 프리앰프의 값부터 다시 읽음
                if self.gain[c - 1] is None and hasattr(self.osc, "query"):
                    v = self.osc.query(f"/headamp/{c:02d}/gain")
                    if v is not None:
                        self.gain[c - 1] = float(v)
                if self.gain[c - 1] is None:
                    print(tr(f"CH{c} 현재 게인을 읽지 못해 건너뜁니다 (믹서 연결 확인)", f"Skipped: could not read the current CH{c} gain (check the mixer connection)"))
                    return
                trim = c in getattr(self.osc, "trim_ch", ())
                g = min(1.0, max(0.0, self.gain[c - 1] + step * (TRIM_STEP if trim else GAIN_STEP)))
                self.gain[c - 1] = g
                self.osc.send_message(f"/headamp/{c:02d}/gain", round(g, 4))
                h = getattr(ha, "ha", {}).get(c)
                for c2 in [k for k, v in getattr(ha, "ha", {}).items() if h is not None and v == h and k != c]:
                    self.gain[c2 - 1] = g             # X32에서 같은 프리앰프를 쓰는 다른 채널
                    self.osc.mirror(f"/headamp/{c2:02d}/gain", round(g, 4))
                db = (trim_db if trim else gain_db)(g)
                word = tr("트림", "trim") if trim else tr("게인", "gain")
                self.last_line = f"  -> CH{c} {word} {db:+.1f} dB"

        elif msg.type in ("note_on", "note_off") and 24 <= msg.note <= 30 and \
                (msg.type == "note_off" or msg.velocity == 0):
            # 네모 버튼을 뗄 때: 채널(1~5)은 불 끄기, AUX·FX1(6·7)은 항상 켜 둠
            self.led(msg.note, msg.note - 24 >= self.CH_STRIPS)

        elif msg.type in ("note_on", "note_off") and msg.note in (91, 92, 94) and \
                (msg.type == "note_off" or msg.velocity == 0):
            self.led(msg.note, False)        # 큐 버튼: 누르는 동안만 불

        elif msg.type in ("note_on", "note_off") and msg.note == NOTE_QL_PAUSE and \
                (msg.type == "note_off" or msg.velocity == 0):
            self.led(NOTE_QL_PAUSE, bool(self.qlab and self.qlab.led_on))   # 일시정지 중이면 불 유지

        elif msg.type in ("note_on", "note_off") and msg.note == NOTE_QL_STOPALL and \
                (msg.type == "note_off" or msg.velocity == 0):
            self.led(NOTE_QL_STOPALL, bool(self.qlab and self.qlab.stop_led_on))   # 재생 중이면 불 유지

        elif msg.type == "note_on" and msg.velocity > 0:
            n = msg.note
            if n in NOTE_MUTE:
                s = n - 16
                # X18: mix/on 1 = 소리 남, 0 = 뮤트
                if s == 7:
                    self.lr_mute = not self.lr_mute
                    self.send("/lr/mix/on", 0 if self.lr_mute else 1)
                elif s == 6:
                    self.fx_rtn_on = not self.fx_rtn_on          # FX1 리턴 뮤트 (= 리버브 전체 소리)
                    self.send("/rtn/1/mix/on", 1 if self.fx_rtn_on else 0)
                elif s == 5:
                    self.aux_mute = not self.aux_mute
                    self.send("/rtn/aux/mix/on", 0 if self.aux_mute else 1)
                else:
                    c = self.ch(s)
                    if c:
                        self.mute[c - 1] = not self.mute[c - 1]
                        self.send(f"/ch/{c:02d}/mix/on", 0 if self.mute[c - 1] else 1)
                self.refresh_leds()
            elif n in NOTE_SOLO:
                s = n - 8
                if s == 7:
                    print(tr("Main LR은 솔로 기능이 없습니다", "Main LR has no solo"))
                    return
                if s in (5, 6):
                    attr = "aux_solo" if s == 5 else "fxr_solo"
                    setattr(self, attr, not getattr(self, attr))
                    self.send(f"/-stat/solosw/{self.FIXED[s][2]}", 1 if getattr(self, attr) else 0)
                    self.refresh_leds()
                    return
                c = self.ch(s)
                if c:
                    self.solo[c - 1] = not self.solo[c - 1]
                    self.send(f"/-stat/solosw/{c:02d}", 1 if self.solo[c - 1] else 0)
                    self.refresh_leds()
            elif n in NOTE_REC:
                self.toggle_fx(n)
            elif 24 <= n <= 30:
                self.led(n, True)              # 누르는 동안만 불 켜짐
                self.reset_fader(n - 24)
            elif n == 31:
                self.refresh_leds()            # 8번(Main LR) 네모: 기능 없음
            elif n in (NOTE_QL_PREV, NOTE_QL_NEXT, NOTE_QL_STOP, NOTE_QL_PLAY, NOTE_QL_PLAYING):
                self.qlab_button(n)
            elif n in (NOTE_VOL_UP, NOTE_VOL_DOWN):
                self.sys_volume(1 if n == NOTE_VOL_UP else -1)
            elif n in (NOTE_CUR_LEFT, NOTE_CUR_RIGHT):
                self.arrow_key(n == NOTE_CUR_RIGHT)
            elif n in (NOTE_BANK_LEFT, NOTE_CH_LEFT):
                self.set_bank(self.bank - 1)
            elif n in (NOTE_BANK_RIGHT, NOTE_CH_RIGHT):
                self.set_bank(self.bank + 1)
            else:
                print(tr(f"[버튼 확인] 방금 누른 키의 번호: {n} (아직 기능 없음)", f"[Button check] Number of the key you just pressed: {n} (no function yet)"))

    _key_warned = False

    def arrow_key(self, right):
        """◀ ▶ 버튼 → 키보드 좌우 방향키 (고른 프로그램으로 전달)"""
        if not mac_worker().key(lambda: self._arrow_key(right)):
            print(tr("⚠ 창 전환이 밀려 있어 방금 누른 ◀ ▶는 보내지 않았습니다", "⚠ Window switching is still busy, so that ◀ ▶ press was not sent"))

    def _arrow_key(self, right):
        name = "→" if right else "←"
        try:
            ok = send_arrow_key(right)
        except Exception as e:
            print(tr(f"방향키 보내기 실패: {e}", f"Sending the arrow key failed: {e}"))
            return
        if ok == "":
            self.last_line = tr(f"  {KEY_TARGET_NAMES.get(KEY_TARGET, KEY_TARGET)}: 실행 중인 창을 찾지 못했습니다", f"  {KEY_TARGET_NAMES.get(KEY_TARGET, KEY_TARGET)}: no open window found")
            return
        if ok == "!":
            self.last_line = tr(f"  ⚠ {KEY_TARGET_NAMES.get(KEY_TARGET, KEY_TARGET)} 창으로 전환이 막혀 키를 보내지 않았습니다 (한 번 더 누르십시오)", f"  ⚠ Could not switch to {KEY_TARGET_NAMES.get(KEY_TARGET, KEY_TARGET)}, so no key was sent (press once more)")
            print(self.last_line.strip())
            return
        if ok:
            self.last_line = tr(f"  키보드 {name}", f"  Keyboard {name}") + (f"  →  {ok}" if isinstance(ok, str) else "")
        elif not Bridge._key_warned:
            Bridge._key_warned = True
            print(tr(f"⚠ 방향키를 보내려면 맥에서 한 번 허용이 필요합니다: 시스템 설정 > 개인정보 보호 및 보안 > "
                  f"손쉬운 사용에서 '{APP_NAME}'을 켜십시오. 켠 뒤에도 안 되면 앱을 다시 여십시오. (다른 프로그램에 키 입력을 보내는 앱은 모두 필요)",
                  f"⚠ To send arrow keys, macOS needs your permission once: turn on '{APP_NAME}' in System Settings > Privacy & Security > "
                  f"Accessibility. If it still does not work, reopen the app. (Every app that sends keys to other apps needs this)"))
        else:
            self.last_line = tr("  ⚠ 손쉬운 사용 허용이 필요해 방향키를 보내지 않았습니다", "  ⚠ Arrow key not sent: Accessibility permission needed")

    _sysvol = None
    vol_show = None

    def sys_volume(self, direction):
        """▲ ▼ 버튼 → 이 컴퓨터의 볼륨"""
        if Bridge._sysvol is None:
            Bridge._sysvol = SysVolume()
        name = tr("맥", "Mac")
        arrow = "▲" if direction > 0 else "▼"

        def done(level):
            self.vol_show = level          # 화면 표시용 (App이 읽어 감)
            self.last_line = (tr(f"  {name} 볼륨 {arrow} {level}%", f"  {name} volume {arrow} {level}%") if level is not None
                              else tr(f"  {name} 볼륨 {arrow}", f"  {name} volume {arrow}"))
        Bridge._sysvol.nudge(direction, done)

    def qlab_button(self, n):
        """재생 버튼 줄 → 큐 프로그램 조작: ▶ GO / ■ 일시정지·다시 재생 / ● 전체 정지 / ◀◀ ▶▶ 큐 선택"""
        q = self.qlab
        if q is None:
            print(tr(f"[버튼 확인] 재생 줄 버튼 (번호 {n}) — 큐 프로그램 연동이 꺼져 있습니다 ('큐 프로그램 연동' 켜기)", f"[Button check] Transport button (number {n}) — the cue app link is off (turn on 'Cue app link')"))
            return
        name = q.button(n)
        self.want_front = "qlab"
        self.front_seq += 1
        self.led(n, True if n != NOTE_QL_PAUSE else q.led_on)
        self.led(NOTE_QL_PAUSE, q.led_on)
        if name is None:                       # GoPause: 키를 실제로 보낸 뒤에 결과를 알림
            return
        print(f"{q.NAME} {name}")
        self.last_line = f"  {q.NAME} {name}"

    def on_qlab_playing(self, playing):
        """QLab이 알려 준 재생·일시정지 상태가 바뀔 때"""
        q = self.qlab
        self.led(NOTE_QL_PAUSE, bool(q and q.led_on))
        self.led(NOTE_QL_STOPALL, bool(q and q.stop_led_on))
        self.last_line = (tr("  큐 프로그램: 재생 중", "  Cue app: playing") if playing else
                          tr("  큐 프로그램: 일시정지", "  Cue app: paused") if q and q.paused else
                          tr("  큐 프로그램: 정지", "  Cue app: stopped"))


class GoPauseLink:
    """같은 맥의 GoPause(자체 제작 큐 플레이어)를 조작. 키보드로 조작되므로 GoPause를 맨 앞으로 가져온 뒤
    키를 보낸다: ▶ Space=GO, ● Esc=전체 정지, ◀◀▶▶ ↑↓=큐 선택, ■ P=일시정지"""
    NAME = "GoPause"
    MAP = {NOTE_QL_PLAY: ("space", "▶ GO"), NOTE_QL_STOPALL: ("esc", Both("● 전체 정지", "● Stop all")),
           NOTE_QL_PREV: ("up", Both("◀◀ 이전 큐 선택", "◀◀ Previous cue")), NOTE_QL_NEXT: ("down", Both("▶▶ 다음 큐 선택", "▶▶ Next cue")),
           NOTE_QL_PAUSE: ("p", Both("■ 일시정지/다시 재생", "■ Pause/resume"))}

    def __init__(self, bridge=None, on_playing=None):
        self.bridge = bridge
        self.playing = False
        self.paused = False
        self.stop_led_on = False
        self.started = False        # ▶를 누른 뒤인지 (GoPause는 상태를 알려 주지 않아서, 누른 것만으로 짐작)
        self.running = True         # GoPause가 켜져 있는지 (App이 2초마다 확인)
        self.alive = True

    @staticmethod
    def find():
        return mac_find_app(lambda x: "gopause" in _name(x).lower() or "gopause" in _bid(x))

    @property
    def led_on(self):
        return self.paused

    def button(self, n):
        def job():
            line = f"  {self.NAME} " + self._send(n)
            print(line.strip())
            if self.bridge is not None:
                self.bridge.last_line = line
                self.bridge.led(NOTE_QL_PAUSE, self.led_on)
        if not mac_worker().key(job):
            print(tr("⚠ 창 전환이 밀려 있어 방금 누른 버튼은 보내지 않았습니다", "⚠ Window switching is still busy, so that press was not sent"))
        return None

    def _send(self, n):
        key, name = self.MAP[n]
        name = str(name)
        if not ax_trusted(prompt=not Bridge._key_warned):
            Bridge._key_warned = True
            return name + tr(f" ⚠ 보내지 않음 — 시스템 설정 > 개인정보 보호 및 보안 > 손쉬운 사용에서 '{APP_NAME}'을 켜십시오",
                             f" ⚠ not sent — turn on '{APP_NAME}' in System Settings > Privacy & Security > Accessibility")
        a = self.find()
        if a is None:
            return name + tr(" ⚠ GoPause가 켜져 있지 않습니다", " ⚠ GoPause is not running")
        if not mac_bring_control(a) or not mac_send_key(a.processIdentifier(), KVK[key]):
            # 전환이 막혔을 때 키를 보내면 슬라이드 쇼 등 엉뚱한 곳으로 들어가므로 보내지 않음
            return name + tr(" ⚠ 전환 실패, 보내지 않음 — 한 번 더 누르십시오", " ⚠ could not switch, not sent — press once more")
        if n == NOTE_QL_PAUSE:
            self.paused = self.started and not self.paused
        elif n in (NOTE_QL_PLAY, NOTE_QL_STOPALL):
            self.paused, self.started = False, n == NOTE_QL_PLAY
        return name

    def close(self):
        self.alive = False


CUE_APPS = {"qlab": "QLab", "gopause": "GoPause"}


# ---------------------------------------------------------------- 블루투스(BLE-MIDI)
BLE_MIDI_SERVICE = "03b80e5a-ede8-4b33-a751-6ce34ec4c700"
BLE_MIDI_CHAR = "7772e5db-3868-4112-a1a9-f2669d106bf3"
BT_LABEL = Both("블루투스 (SMC-Mixer 무선 연결)", "Bluetooth (wireless)")
BATTERY_CHAR = "00002a19-0000-1000-8000-00805f9b34fb"   # 표준 배터리 잔량 (Battery Service)
BT_HELP = Both(" ① SMC-Mixer 전원과 BT 표시등(깜박임) 확인\n"
               " ② '오디오 MIDI 설정 > MIDI 스튜디오 > Bluetooth'에서 SMC-Mixer가 연결돼 있으면 '연결 해제'\n"
               "    (또는 거기서 연결한 뒤, 컨트롤러 목록에서 블루투스 대신 'SMC-Mixer' 포트를 선택해도 됩니다)\n"
               f" ③ 시스템 설정 > 개인정보 보호 및 보안 > Bluetooth에서 '{APP_NAME}' 켜기\n"
               " ④ 휴대폰 등 다른 기기의 연결 해제 후, SMC-Mixer 전원을 껐다 켜고 다시 시도",
               " ① Check that the SMC-Mixer is on and its BT light is blinking\n"
               " ② If it is already connected in Audio MIDI Setup > MIDI Studio > Bluetooth, disconnect it there\n"
               "    (or connect it there and pick the 'SMC-Mixer' port instead of Bluetooth in the controller list)\n"
               f" ③ Turn on '{APP_NAME}' in System Settings > Privacy & Security > Bluetooth\n"
               " ④ Disconnect phones and other devices, switch the SMC-Mixer off and on, and try again")


def parse_ble_midi(data):
    """BLE-MIDI 패킷 -> mido.Message 목록"""
    msgs = []
    if len(data) < 2:
        return msgs
    i, running = 1, None
    n = len(data)
    while i < n:
        b = data[i]
        if b & 0x80:                       # 타임스탬프 바이트
            i += 1
            if i >= n:
                break
            b = data[i]
            if b & 0x80:                   # 상태 바이트
                running = b
                i += 1
                if running == 0xF0:        # SysEx는 건너뜀
                    while i < n and data[i] != 0xF7:
                        i += 1
                    i += 1
                    running = None
                    continue
        if running is None or running >= 0xF0:
            i += 1
            continue
        size = 1 if (running & 0xF0) in (0xC0, 0xD0) else 2
        body = list(data[i:i + size])
        i += size
        if len(body) == size and all(x < 0x80 for x in body):
            try:
                msgs.append(mido.Message.from_bytes([running] + body))
            except Exception:
                pass
    return msgs


async def find_connected_mac(keyword):
    """macOS: 이미 이 맥에 연결돼 있어 검색에 안 보이는 SMC-Mixer를 찾아 BLEDevice로 돌려줌 (없으면 None)

    앱만 종료·중지되고 맥과 기기의 블루투스 연결은 남아 있으면 기기가 검색 신호를 내지 않는다."""
    try:
        from bleak import BleakScanner
        from bleak.backends.device import BLEDevice
        from CoreBluetooth import CBUUID
        sc = BleakScanner()
        mgr = sc._backend._manager
        await mgr.wait_until_ready()
        cm = mgr.central_manager
        found = cm.retrieveConnectedPeripheralsWithServices_([CBUUID.UUIDWithString_(BLE_MIDI_SERVICE)]) or []
        pick = None
        for per in found:
            if keyword in (per.name() or "").lower():
                pick = per
                break
        if pick is None and len(found) == 1:
            pick = found[0]
        if pick is None:
            return None
        return BLEDevice(pick.identifier().UUIDString(), pick.name(), (pick, mgr))
    except Exception as e:
        print(tr(f"(이미 연결된 기기 조회 실패: {type(e).__name__}: {e})", f"(Looking up connected devices failed: {type(e).__name__}: {e})"))
        return None


class BatterySmoother:
    """SMC-Mixer가 보내는 잔량은 전압으로 어림한 값이라 0%↔35%처럼 출렁인다.
    최근 값들의 가운데 값(중앙값)을 5% 단위로 보여 주고, 5% 이상 차이가 날 때만 숫자를 바꾼다."""
    WINDOW = 180.0       # 최근 3분
    MAX_SAMPLES = 30

    def __init__(self):
        self.samples = []    # [(시각, 값)]
        self.shown = None

    def add(self, pct):
        import time as _t
        now = _t.monotonic()
        self.samples.append((now, max(0, min(100, int(pct)))))
        recent = [v for t, v in self.samples if now - t <= self.WINDOW]
        if len(recent) < 3:                       # 드문드문 읽을 때(유선)는 최근 몇 개라도 사용
            recent = [v for _t2, v in self.samples[-5:]]
        self.samples = [x for x in self.samples if now - x[0] <= self.WINDOW][-self.MAX_SAMPLES:] or self.samples[-5:]
        vals = sorted(recent)
        mid = vals[len(vals) // 2] if len(vals) % 2 else (vals[len(vals) // 2 - 1] + vals[len(vals) // 2]) / 2
        val = int(round(mid / 5.0)) * 5
        if self.shown is None or abs(val - self.shown) >= 5:
            self.shown = val
        return self.shown


class BatteryProbe:
    """유선(USB) 연결 중에도 블루투스로 잠깐 접속해 배터리 잔량만 읽고 바로 끊음 (2분마다)"""
    INTERVAL = 120

    def __init__(self, keyword="SMC"):
        import asyncio
        import threading
        self.asyncio = asyncio
        self.keyword = keyword.lower()
        self.battery = None        # 0~100
        self.status = tr("확인 중…", "checking…")
        self.alive = True
        self.wake = threading.Event()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        loop = self.asyncio.new_event_loop()
        self.asyncio.set_event_loop(loop)
        while self.alive:
            try:
                loop.run_until_complete(self._once())
            except Exception as e:
                self.status = (tr("블루투스가 꺼져 있거나 허용 안 됨", "Bluetooth is off or not allowed") if "Bluetooth" in type(e).__name__ else
                               tr(f"확인 실패 ({type(e).__name__})", f"check failed ({type(e).__name__})"))
            self.wake.wait(self.INTERVAL)
            self.wake.clear()

    async def _once(self):
        try:
            from bleak import BleakClient, BleakScanner
        except Exception:
            self.status = tr("블루투스 부품(bleak) 없음", "no Bluetooth part (bleak)")
            return
        dev = None
        found = await BleakScanner.discover(timeout=4.0, return_adv=True)
        for d, adv in found.values():
            if self.keyword in (d.name or adv.local_name or "").lower():
                dev = d
                break
        if dev is None:
            self.status = tr("SMC-Mixer 블루투스(BT)가 꺼져 있어 확인 불가", "SMC-Mixer Bluetooth (BT) is off, cannot check") if self.battery is None else self.status
            return
        client = BleakClient(dev)
        try:
            await client.connect(timeout=10.0)
            data = await client.read_gatt_char(BATTERY_CHAR)
            if data:
                if not hasattr(self, "_smooth"):
                    self._smooth = BatterySmoother()
                self.battery = self._smooth.add(int(data[0]))
                self.status = "ok"
        except Exception:
            if self.battery is None:
                self.status = tr("이 기기는 배터리 정보를 알려 주지 않음", "this device does not report its battery")
        finally:
            try:
                await client.disconnect()
            except Exception:
                pass

    def close(self):
        self.alive = False
        self.wake.set()


class BleLink:
    """SMC-Mixer에 블루투스로 직접 연결 (별도 스레드에서 동작)"""

    def __init__(self, on_message, keyword="SMC"):
        import asyncio
        import threading
        self.asyncio = asyncio
        self.on_message = on_message
        self.keyword = keyword.lower()
        self.loop = asyncio.new_event_loop()
        self.client = None
        self.stop_evt = None
        self.ready = threading.Event()
        self.error = None
        self.name = None
        self.battery = None       # 0~100 (%), None = 모름
        self.battery_supported = None
        self.charging = False     # 잔량이 올라가고 있으면 True (충전 중으로 판단)
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        self.asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._main())

    async def _main(self):
        from bleak import BleakClient, BleakScanner
        self.stop_evt = self.asyncio.Event()

        def make_client(target):
            return BleakClient(target, disconnected_callback=self._on_disc)

        async def rescan(seconds=6.0):
            found = await BleakScanner.discover(timeout=seconds, return_adv=True)
            for d, adv in found.values():
                nm = (d.name or adv.local_name or "")
                uuids = [u.lower() for u in (adv.service_uuids or [])]
                if self.keyword in nm.lower() or BLE_MIDI_SERVICE in uuids:
                    self.name = nm or d.address
                    return d
            return None
        try:
            print(tr("블루투스 검색 중... (SMC-Mixer 전원을 켜 두십시오)", "Searching over Bluetooth... (keep the SMC-Mixer switched on)"))
            dev = None
            for _ in range(3):
                found = await BleakScanner.discover(timeout=5.0, return_adv=True)
                for d, adv in found.values():
                    nm = (d.name or adv.local_name or "")
                    uuids = [u.lower() for u in (adv.service_uuids or [])]
                    if self.keyword in nm.lower() or BLE_MIDI_SERVICE in uuids:
                        dev = d
                        self.name = nm or d.address
                        break
                if dev:
                    break
                # 앱만 꺼지고 맥과 기기의 연결은 남아 있으면 검색에 안 보인다 → 이미 연결된 기기에서 찾기
                dev = await find_connected_mac(self.keyword)
                if dev:
                    self.name = dev.name or dev.address
                    print(tr("이미 이 맥에 연결돼 있는 SMC-Mixer를 찾았습니다", "Found an SMC-Mixer that is already connected to this Mac"))
                    break
            if not dev:
                raise RuntimeError(tr("SMC-Mixer를 찾지 못했습니다.\n", "SMC-Mixer not found.\n") + BT_HELP)
            print(tr(f"찾음: {self.name}  연결 중...", f"Found: {self.name}  connecting..."))
            self.client = make_client(dev)
            last = None
            for attempt in range(1, 4):
                try:
                    await self.client.connect(timeout=8.0 if attempt == 1 else 20.0)
                    last = None
                    break
                except Exception as e:
                    last = e
                    print(tr(f"연결 시도 {attempt}/3 실패 ({type(e).__name__}) ...", f"Connection attempt {attempt}/3 failed ({type(e).__name__}) ..."))
                    try:
                        await self.client.disconnect()
                    except Exception:
                        pass
                    await self.asyncio.sleep(1.0)
                    found = await BleakScanner.discover(timeout=5.0, return_adv=True)
                    for d, adv in found.values():
                        nm = (d.name or adv.local_name or "")
                        if self.keyword in nm.lower():
                            print(tr(f"다시 찾음: {nm}  재연결...", f"Found again: {nm}  reconnecting..."))
                            self.client = make_client(d)
                            break
                    await self.asyncio.sleep(1.5)
            if last is not None:
                raise RuntimeError(tr(f"연결 시간 초과 ({type(last).__name__}).\n", f"Connection timed out ({type(last).__name__}).\n") + BT_HELP)
            print(tr("연결됨. MIDI 신호 수신 준비 중...", "Connected. Getting ready to receive MIDI..."))
            for fix in range(3):
                if self._has_midi():
                    break
                seen = self._service_list()
                print(tr(f"MIDI 신호 통로를 찾지 못했습니다 (보이는 서비스: {seen or '없음'})", f"MIDI channel not found (visible services: {seen or 'none'})"))
                if fix == 2:
                    raise RuntimeError(
                        tr("SMC-Mixer의 MIDI 신호 통로가 보이지 않습니다.\n", "The SMC-Mixer's MIDI channel is not visible.\n") + BT_HELP)
                print(tr("연결을 끊고 새로 연결합니다...", "Disconnecting and connecting again..."))
                try:
                    await self.client.disconnect()
                except Exception:
                    pass
                await self.asyncio.sleep(2.0)
                d = await rescan(8.0)
                if d is None:
                    print(tr("다시 검색했지만 보이지 않습니다 — SMC-Mixer 전원을 껐다 켜 주십시오. 계속 찾는 중...", "Still not visible — please switch the SMC-Mixer off and on. Searching..."))
                    await self.asyncio.sleep(3.0)
                    d = await rescan(10.0)
                if d is None:
                    continue
                print(tr(f"다시 찾음: {self.name}  새로 연결 중...", f"Found again: {self.name}  making a new connection..."))
                self.client = make_client(d)
                try:
                    await self.client.connect(timeout=20.0)
                except Exception as e:
                    print(tr(f"재연결 실패 ({type(e).__name__})", f"Reconnecting failed ({type(e).__name__})"))
            await self.client.start_notify(BLE_MIDI_CHAR, self._on_notify)
        except Exception as e:
            self.error = f"{type(e).__name__}: {e}" if str(e) else type(e).__name__
            self.ready.set()
            return
        self.ready.set()
        await self._battery_loop()
        try:
            await self.client.disconnect()
        except Exception:
            pass

    def _has_midi(self):
        try:
            return self.client.services.get_characteristic(BLE_MIDI_CHAR) is not None
        except Exception:
            return False

    def _service_list(self):
        try:
            return ", ".join(sorted(sv.uuid[:8] for sv in self.client.services))
        except Exception:
            return ""

    async def _read_battery(self):
        try:
            data = await self.client.read_gatt_char(BATTERY_CHAR)
            if data:
                self._set_battery(int(data[0]))
                self.battery_supported = True
                return True
        except Exception:
            pass
        if self.battery_supported is None:
            self.battery_supported = False
            print(tr("(이 SMC-Mixer는 블루투스로 배터리 잔량을 알려 주지 않습니다)", "(This SMC-Mixer does not report its battery over Bluetooth)"))
        return False

    async def _battery_loop(self):
        """연결 중 1분마다 배터리 잔량을 읽음. 멈추라는 신호가 오면 종료"""
        if await self._read_battery():
            print(tr(f"🔋 SMC-Mixer 배터리 {self.battery}%", f"🔋 SMC-Mixer battery {self.battery}%"))
            try:
                await self.client.start_notify(BATTERY_CHAR, self._on_battery)
            except Exception:
                pass
        while not self.stop_evt.is_set():
            try:
                await self.asyncio.wait_for(self.stop_evt.wait(), timeout=60)
            except self.asyncio.TimeoutError:
                if self.battery_supported and self.client.is_connected:
                    old = self.battery
                    await self._read_battery()
                    if self.battery is not None and old is not None and self.battery <= 20 < old:
                        print(tr(f"⚠ SMC-Mixer 배터리 부족 ({self.battery}%) — 충전해 주십시오", f"⚠ SMC-Mixer battery low ({self.battery}%) — please charge it"))

    def _set_battery(self, pct):
        # 잔량이 출렁이므로 값이 오른다고 '충전 중'으로 보지 않는다 (충전 중 표시는 USB가 꽂혔을 때만)
        if not hasattr(self, "_smooth"):
            self._smooth = BatterySmoother()
        self.battery = self._smooth.add(pct)

    def _on_battery(self, _h, data):
        if data:
            self._set_battery(int(bytes(data)[0]))

    def _on_disc(self, _client):
        if self.stop_evt and not self.stop_evt.is_set():
            print(tr("⚠ 블루투스 연결이 끊어졌습니다. [연동 중지] 후 다시 시작하십시오.", "⚠ Bluetooth connection lost. Press [Stop link], then start again."))

    def _on_notify(self, _handle, data):
        for m in parse_ble_midi(bytes(data)):
            self.on_message(m)

    def send(self, msg):
        """LED 표시용 MIDI 출력"""
        if not (self.client and self.client.is_connected):
            return
        pkt = bytes([0x80, 0x80] + msg.bytes())
        self.asyncio.run_coroutine_threadsafe(
            self.client.write_gatt_char(BLE_MIDI_CHAR, pkt, response=False), self.loop)

    def close(self):
        if self.stop_evt:
            self.loop.call_soon_threadsafe(self.stop_evt.set)
        self.thread.join(timeout=5)


LOG = queue.Queue()


class QueueWriter:
    """print() 출력을 창의 기록칸으로 보냄"""
    def write(self, s):
        if s.strip():
            LOG.put(s.rstrip())

    def flush(self):
        pass


sys.stdout = QueueWriter()
sys.stderr = QueueWriter()


def load_settings():
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_settings(d):
    try:
        merged = load_settings()
        merged.update(d)
        d = merged
        with open(SETTINGS, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False)
    except Exception:
        pass


# ---------------------------------------------------------------- 디자인 (색 · 공용 위젯)
C = dict(
    bg="#0d0f13", side="#12151b", card="#191d25", line="#262b36", field="#0e1117",
    text="#e9ecf2", sub="#9aa3b5", dim="#5f6779",
    accent="#2dd4bf", accent2="#169e8f", accent_ink="#05211d",
    red="#f05252", yellow="#facc15", orange="#fb923c", purple="#a78bfa",
    mint="#5eead4", amber="#f5a524", green="#34d399",
)
SIDEBAR_W = 420
APP_VERSION = "2.0.0"

# ---------------------------------------------------------------- 새 버전 알림
# 켤 때 한 번, 공개 저장소의 릴리스에서 '맥용 파일'만 찾는다 (윈도우용만 새로 나왔을 때는 알리지 않음). 받기는 사용자가 누를 때만(브라우저로), 스스로 바꾸거나 다시 켜지 않는다.
# 인터넷이 없거나 확인에 실패하거나 릴리스가 없으면 아무 표시 없이 평소처럼 동작한다.
UPDATE_REPO = "issuuta/smc-x18-bridge"       # 공개 저장소 주소는 여기 한 곳에서만 바꾼다
UPDATE_ASSET = r"(?:ISSUUTA-MIXER|XR18-MIDI-MIXER)-MAC-v(\d+(?:\.\d+)+)\.zip"   # 릴리스에 올린 파일 이름에서 이 운영체제용 버전을 읽는다


def version_tuple(v):
    """'1.8.0' → (1, 8, 0)"""
    return tuple(int(x) for x in v.split("."))


def fetch_releases(timeout=6):
    """최근 릴리스 정보(목록). 못 받으면 None"""
    url = f"https://api.github.com/repos/{UPDATE_REPO}/releases?per_page=20"
    agent = f"issuuta-mixer-mac/{APP_VERSION}"
    try:
        import urllib.request
        req = urllib.request.Request(url, headers={"User-Agent": agent, "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read(1_000_000))
    except Exception:
        pass
    try:   # 파이썬이 인증서를 못 찾는 환경(맥 독립 실행 앱 등)에서는 운영체제에 들어 있는 curl로
        import subprocess
        out = subprocess.run(["curl", "-fsSL", "--proto", "=https", "--max-time", str(timeout), "-A", agent, url],
                             stdin=subprocess.DEVNULL, capture_output=True,
                             timeout=timeout + 2).stdout
        return json.loads(out)
    except Exception:
        return None


def newer_release(data, current=None):
    """릴리스 목록에 지금보다 새 맥용 파일이 있으면 (버전, 받을 주소), 아니면 None"""
    import re
    try:
        now, best = version_tuple(current or APP_VERSION), None
        for rel in data or []:
            if rel.get("draft") or rel.get("prerelease"):
                continue
            for a in rel.get("assets") or []:
                m = re.fullmatch(UPDATE_ASSET, a.get("name") or "")
                url = a.get("browser_download_url") or ""
                if not m or not re.match(r"https://github\.com/issuuta/[\w.-]+/releases/download/", url):      # 저장소 이름이 바뀌어도 알림이 이어지게
                    continue
                v = version_tuple(m.group(1))
                if v > now and (best is None or v > best[0]):
                    best = (v, m.group(1), url)
        return best[1:] if best else None
    except Exception:
        return None


def rrect(cv, x1, y1, x2, y2, r, **kw):
    """둥근 모서리 사각형"""
    r = max(0.0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = (x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y1 + r,
           x2, y2 - r, x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2,
           x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1)
    return cv.create_polygon(pts, smooth=True, **kw)


def shade(color, k):
    """색을 밝게(k>0) / 어둡게(k<0)"""
    h = color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if k >= 0:
        r, g, b = (int(c + (255 - c) * k) for c in (r, g, b))
    else:
        r, g, b = (int(c * (1 + k)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


class PillButton(tk.Canvas):
    """둥근 버튼 (마우스 올림·누름 효과, 맥에서도 색 그대로)"""

    def __init__(self, master, text="", command=None, bg=None, fg="#ffffff", height=46,
                 font=None, radius=10, width=None):
        kw = {"width": width} if width else {}
        super().__init__(master, height=height, bg=master.cget("bg"), highlightthickness=0,
                         bd=0, cursor="hand2", **kw)
        self._text, self._fill, self._fg, self._cmd = text, bg or C["accent"], fg, command
        self._font, self._r = font or (FONT_UI, 13, "bold"), radius
        self._dis = self._hover = self._press = False
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Enter>", lambda e: self._set(hover=True))
        self.bind("<Leave>", lambda e: self._set(hover=False, press=False))
        self.bind("<ButtonPress-1>", lambda e: self._set(press=True))
        self.bind("<ButtonRelease-1>", self._release)

    def _set(self, **kw):
        for k, v in kw.items():
            setattr(self, "_" + k, v)
        self._draw()

    def _release(self, e):
        inside = 0 <= e.x <= self.winfo_width() and 0 <= e.y <= self.winfo_height()
        self._set(press=False)
        if inside and not self._dis and self._cmd:
            self._cmd()

    def _draw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4:
            return
        fill = "#2a2f3a" if self._dis else self._fill
        if not self._dis:
            fill = shade(fill, -0.18) if self._press else (shade(fill, 0.12) if self._hover else fill)
        rrect(self, 1, 1, w - 1, h - 1, self._r, fill=fill, outline=fill)
        self.create_text(w / 2, h / 2, text=self._text, font=self._font,
                         fill=C["sub"] if self._dis else self._fg)

    def configure(self, cnf=None, **kw):
        changed = False
        for k in ("text", "bg", "fg", "command"):
            if k in kw:
                setattr(self, {"text": "_text", "bg": "_fill", "fg": "_fg", "command": "_cmd"}[k], kw.pop(k))
                changed = True
        if "state" in kw:
            self._dis = kw.pop("state") == "disabled"
            self.configure(cursor="arrow" if self._dis else "hand2")
            changed = True
        res = super().configure(cnf, **kw) if (cnf or kw) else None
        if changed:
            self._draw()
        return res

    config = configure


class Toggle(tk.Canvas):
    """켜기/끄기 스위치"""

    def __init__(self, master, variable, command=None):
        super().__init__(master, width=46, height=26, bg=master.cget("bg"), highlightthickness=0,
                         bd=0, cursor="hand2")
        self.var, self.cmd = variable, command
        self.bind("<Button-1>", self._click)
        variable.trace_add("write", lambda *a: self._draw())
        self._draw()

    def _draw(self):
        self.delete("all")
        on = bool(self.var.get())
        rrect(self, 2, 3, 44, 23, 10, fill=C["accent"] if on else "#2b313d", outline="")
        x = 34 if on else 12
        self.create_oval(x - 8, 5, x + 8, 21, fill="#ffffff" if on else "#c3c9d5", outline="")

    def _click(self, _e):
        self.var.set(not self.var.get())
        if self.cmd:
            self.cmd()


class Segmented(tk.Canvas):
    """여러 항목 중 하나를 고르는 버튼 묶음"""

    def __init__(self, master, options, variable, command=None, height=34):
        super().__init__(master, height=height, bg=master.cget("bg"), highlightthickness=0,
                         bd=0, cursor="hand2")
        self.opts, self.var, self.cmd = options, variable, command
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Button-1>", self._click)
        variable.trace_add("write", lambda *a: self._draw())

    def _draw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 10:
            return
        rrect(self, 1, 1, w - 1, h - 1, 9, fill=C["field"], outline=C["line"])
        sw = (w - 6) / len(self.opts)
        for i, (val, label) in enumerate(self.opts):
            x1 = 3 + i * sw
            sel = self.var.get() == val
            if sel:
                rrect(self, x1 + 1, 4, x1 + sw - 1, h - 4, 7, fill="#2a3344", outline="#36415a")
            self.create_text(x1 + sw / 2, h / 2, text=label, fill=C["text"] if sel else C["sub"],
                             font=(FONT_UI, 11, "bold" if sel else "normal"))

    def _click(self, e):
        w = self.winfo_width()
        i = min(len(self.opts) - 1, max(0, int((e.x - 3) / ((w - 6) / len(self.opts)))))
        self.var.set(self.opts[i][0])
        if self.cmd:
            self.cmd()


class Chip(tk.Frame):
    """연결 상태 표시 칸 (점 색: 회색=꺼짐, 초록=정상, 주황=대기, 빨강=오류)"""
    COLORS = {"off": "#4a5162", "ok": C["green"], "wait": C["amber"], "err": C["red"]}

    def __init__(self, master, title):
        super().__init__(master, bg=C["field"], highlightthickness=1, highlightbackground=C["line"])
        tk.Label(self, text=title, bg=C["field"], fg=C["dim"], font=(FONT_UI, 9)).pack(anchor="w", padx=10, pady=(5, 0))
        row = tk.Frame(self, bg=C["field"])
        row.pack(anchor="w", padx=10, pady=(0, 6))
        self.dot = tk.Canvas(row, width=10, height=10, bg=C["field"], highlightthickness=0)
        self.dot.pack(side="left")
        self.lbl = tk.Label(row, text="", bg=C["field"], fg=C["text"], font=(FONT_UI, 11, "bold"))
        self.lbl.pack(side="left", padx=(6, 0))
        self._key = None
        self.set("off", "—")

    def set(self, state, text):
        if (state, text) == self._key:
            return
        self._key = (state, text)
        self.dot.delete("all")
        self.dot.create_oval(1, 1, 9, 9, fill=self.COLORS[state], outline="")
        self.lbl.configure(text=text, fg=C["text"] if state != "off" else C["sub"])


class VolumeHUD:
    """맥 볼륨 표시 화면 (시스템 권한 없이 앱이 직접 띄움). 1.5초 뒤 사라짐."""
    W, H, SEG = 220, 220, 16

    def __init__(self, root):
        self.root = root
        self.win = None
        self._job = None

    def show(self, level):
        if self.win is None or not self.win.winfo_exists():
            w = self.win = tk.Toplevel(self.root)
            w.overrideredirect(True)
            try:
                w.attributes("-topmost", True)
                w.attributes("-alpha", 0.92)
            except tk.TclError:
                pass
            self.cv = tk.Canvas(w, width=self.W, height=self.H, bg="#1c1c1e", highlightthickness=0)
            self.cv.pack()
        w = self.win
        sw, sh = w.winfo_screenwidth(), w.winfo_screenheight()
        w.geometry(f"{self.W}x{self.H}+{(sw - self.W) // 2}+{int(sh * 0.70) - self.H // 2}")
        self._draw(max(0, min(100, int(level))))
        w.deiconify()
        w.lift()
        if self._job:
            self.root.after_cancel(self._job)
        self._job = self.root.after(1500, self.hide)

    def hide(self):
        self._job = None
        if self.win is not None and self.win.winfo_exists():
            self.win.withdraw()

    def _draw(self, level):
        c, fg, dim = self.cv, "#f2f2f7", "#48484a"
        c.delete("all")
        cx = self.W // 2
        # 스피커
        c.create_polygon(cx - 46, 78, cx - 26, 78, cx - 2, 54, cx - 2, 130, cx - 26, 106, cx - 46, 106,
                         fill=fg, outline=fg)
        if level == 0:
            c.create_line(cx + 14, 76, cx + 46, 108, fill=fg, width=5, capstyle="round")
            c.create_line(cx + 46, 76, cx + 14, 108, fill=fg, width=5, capstyle="round")
        else:
            waves = 1 if level <= 33 else 2 if level <= 66 else 3
            for k in range(waves):
                r = 20 + k * 16
                c.create_arc(cx - r, 92 - r, cx + r, 92 + r, start=-42, extent=84,
                             style="arc", outline=fg, width=5)
        # 눈금 16칸
        n = round(level / 100 * self.SEG)
        x0, y0, sw, gap = 22, 172, 9, 2
        for k in range(self.SEG):
            x = x0 + k * (sw + gap)
            c.create_rectangle(x, y0, x + sw, y0 + 9, fill=fg if k < n else dim, outline="")
        c.create_text(cx, 198, text=f"{level}%", fill="#aeaeb2", font=("Helvetica", 12))


class BatteryIcon(tk.Canvas):
    """배터리 모양 (잔량 막대 + 충전 표시)"""

    def __init__(self, master):
        super().__init__(master, width=46, height=24, bg=master.cget("bg"), highlightthickness=0)
        self.set(None, False)

    def set(self, pct, charging):
        """아이폰처럼: 충전 중이면 초록 막대 + 가운데 번개, 20% 이하는 빨강"""
        self.delete("all")
        known = pct is not None
        edge = C["sub"] if known or charging else C["dim"]
        rrect(self, 2, 4, 38, 20, 5, fill="", outline=edge, width=2)
        rrect(self, 39.5, 9, 43, 15, 1.5, fill=edge, outline="")
        if known and pct > 0:
            col = C["green"] if charging else (C["red"] if pct <= 20 else (C["amber"] if pct <= 40 else "#e9ecf2"))
            rrect(self, 5, 7, 5 + max(4, 30 * min(pct, 100) / 100), 17, 2.5, fill=col, outline="")
        if charging:
            # 번개: 어두운 그림자 위에 흰 번개 (막대 위에서도 또렷하게)
            bolt = (23, 3, 14, 13.5, 19.5, 13.5, 17, 21, 26, 10.5, 20.5, 10.5)
            for dx, dy in ((-1.2, 0), (1.2, 0), (0, -1.2), (0, 1.2)):
                self.create_polygon([v + (dx if i % 2 == 0 else dy) for i, v in enumerate(bolt)],
                                    fill="#0b1f1a", outline="")
            self.create_polygon(bolt, fill="#ffffff", outline="")
        elif not known:
            self.create_text(20, 12, text="?", fill=C["dim"], font=(FONT_UI, 9, "bold"))


def make_entry(parent, show=None, width=None):
    """여백 있는 어두운 입력칸 -> (바깥 틀, 입력칸)"""
    wrap = tk.Frame(parent, bg=C["field"], highlightthickness=1, highlightbackground=C["line"])
    kw = {"show": show} if show else {}
    if width:
        kw["width"] = width
    e = tk.Entry(wrap, bg=C["field"], fg=C["text"], insertbackground=C["text"], relief="flat", bd=0,
                 highlightthickness=0, disabledbackground=C["field"], disabledforeground=C["dim"],
                 font=(FONT_UI, 12), **kw)
    e.pack(fill="x", padx=10, pady=6)
    e.bind("<FocusIn>", lambda ev: wrap.configure(highlightbackground=C["accent"]))
    e.bind("<FocusOut>", lambda ev: wrap.configure(highlightbackground=C["line"]))
    return wrap, e


def make_card(parent, title):
    outer = tk.Frame(parent, bg=C["card"], highlightthickness=1, highlightbackground=C["line"])
    outer.pack(fill="x", padx=18, pady=(0, 10))
    tk.Label(outer, text=title, bg=C["card"], fg=C["dim"], font=(FONT_UI, 10, "bold")).pack(anchor="w", padx=16, pady=(8, 4))
    body = tk.Frame(outer, bg=C["card"])
    body.pack(fill="x", padx=16, pady=(0, 12))
    return body


def setting_row(body, title, desc, variable, command, pady=(0, 0)):
    row = tk.Frame(body, bg=C["card"])
    row.pack(fill="x", pady=pady)
    Toggle(row, variable, command).pack(side="right", padx=(10, 0))
    txt = tk.Frame(row, bg=C["card"])
    txt.pack(side="left", fill="x", expand=True)
    tk.Label(txt, text=title, bg=C["card"], fg=C["text"], font=(FONT_UI, 12, "bold")).pack(anchor="w")
    if desc:
        tk.Label(txt, text=desc, bg=C["card"], fg=C["dim"], font=(FONT_UI, 9), justify="left",
                 wraplength=SIDEBAR_W - 120).pack(anchor="w")
    return row


# ---------------------------------------------------------------- 가상 X18 / 미러 페이더 화면
def fader_db(v):
    """X-Air 페이더 값(0~1) -> dB 표시"""
    if v <= 0.0:
        return "-∞"
    if v >= 0.5:
        db = v * 40 - 30
    elif v >= 0.25:
        db = v * 80 - 50
    elif v >= 0.0625:
        db = v * 160 - 70
    else:
        db = v * 480 - 90
    return f"{db:+.1f}"


def db_to_fader(db):
    """dB -> X-Air 페이더 값(0~1) (눈금 위치 계산용)"""
    if db >= -10:
        return (db + 30) / 40
    if db >= -30:
        return (db + 50) / 80
    if db >= -60:
        return (db + 70) / 160
    return max(0.0, (db + 90) / 480)


class FakeX18:
    """진짜 믹서처럼 OSC 명령을 받아 화면에 보여주는 가상 믹서 (연결 중에는 실제 믹서 미러)

    화면은 가로·세로 같은 비율로만 확대/축소되어 노브·버튼 모양이 찌그러지지 않고,
    남는 세로 공간은 페이더 길이로만 늘어난다 (실제 콘솔처럼)."""
    MARGIN, SCALE_W, STRIP_W, GAP, LR_GAP, LR_W = 18, 34, 56, 6, 20, 66
    TOP_H, LEGEND_H, MIN_H = 54, 36, 560
    # 채널 16개 | AUX · FX1 · MAIN (고정 스트립)
    BASE_W = MARGIN * 2 + SCALE_W + NUM_CH * STRIP_W + (NUM_CH - 1) * GAP + LR_GAP + 2 * (STRIP_W + GAP) + LR_W
    TICKS = [(10, "+10"), (5, "+5"), (0, "0"), (-5, "-5"), (-10, "-10"), (-20, "-20"),
             (-30, "-30"), (-40, "-40"), (-50, "-50"), (-60, "-60"), (None, "-∞")]

    def _pick_bank(self, i):
        """화면의 '뱅크' 칸을 누르면 그 뱅크로 이동"""
        br = getattr(self.app, "bridge", None)
        if br is not None:
            br.set_bank(i)

    def __init__(self, root, app):
        import socket
        import threading
        self.app = app
        self.visible = True
        self.view = None
        self.set_model(MODELS.get(app.mixer_kind.get(), XAIR))
        self.last = None
        self.last_t = 0.0
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            self.sock.bind(("127.0.0.1", X18_PORT))
        except OSError:
            self.sock.bind(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]
        self.alive = True
        threading.Thread(target=self._serve, daemon=True).start()

        self.win = root
        self.cv = tk.Canvas(root, bg=C["bg"], highlightthickness=0, bd=0)
        self.cv.pack(fill="both", expand=True)
        self._sig = None
        self.draw()

    @property
    def state(self):
        return self.view[1]

    def set_model(self, m):
        """기종이 정해지면 그 기종의 채널로 화면을 바꿈"""
        if self.view and self.view[0] is m:
            return
        st = {"/lr/mix/fader": 0.75, "/lr/mix/on": 1, "/lr/mix/pan": 0.5,
              "/rtn/1/mix/on": 1, "/rtn/1/mix/fader": 0.75, "/rtn/1/mix/pan": 0.5,
              "/rtn/aux/mix/fader": 0.75, "/rtn/aux/mix/on": 1, "/rtn/aux/mix/pan": 0.5, f"/rtn/aux/mix/{FX_BUS}/level": 0.0,
              m.aux_gain[0]: 0.5 if m is X32 else 0.25, f"/-stat/solosw/{m.aux_solo}": 0, f"/-stat/solosw/{m.fx_solo}": 0}
        for c in range(1, m.n + 1):
            st.update({f"/ch/{c:02d}/mix/fader": 0.75, f"/ch/{c:02d}/mix/on": 1, f"/ch/{c:02d}/mix/pan": 0.5,
                       f"/headamp/{c:02d}/gain": 0.25, f"/-stat/solosw/{c:02d}": 0, f"/ch/{c:02d}/mix/{FX_BUS}/level": 0.0})
        self.view = (m, st)

    def _serve(self):
        import time as _t
        from pythonosc.osc_message import OscMessage
        from pythonosc.osc_message_builder import OscMessageBuilder
        while self.alive:
            try:
                data, addr = self.sock.recvfrom(4096)
                m = OscMessage(data)
            except Exception:
                continue
            if m.params:                      # 값 설정
                self.state[m.address] = m.params[0]
                self.last = m.address
                self.last_t = _t.time()
            elif m.address in self.state:     # 값 요청 -> 응답
                b = OscMessageBuilder(address=m.address)
                b.add_arg(self.state[m.address])
                try:
                    self.sock.sendto(b.build().dgram, addr)
                except Exception:
                    pass

    def draw(self):
        if not self.alive:
            return
        try:
            if self.visible:
                self._draw()
        except Exception as e:
            if not getattr(self, "_err_shown", False):
                self._err_shown = True
                print(tr(f"페이더 화면 그리기 오류: {e}", f"Fader view drawing error: {e}"))
        self.cv.after(50, self.draw)

    def _draw(self):
        import time as _t
        cv = self.cv
        cw, chh = cv.winfo_width(), cv.winfo_height()
        if cw < 60 or chh < 60:
            return
        br = self.app.bridge
        m, st = self.view
        hot = self.last if _t.time() - self.last_t < 1.5 else None
        osc = getattr(self.app, "osc", None)
        real = osc.real_ok if osc else None
        phys = tuple(br.phys) if br else ()
        picked = tuple(br.picked) if br else ()
        name = (osc.name if osc else "") or tr("믹서", "mixer")
        trims = osc.trim_ch if osc else set()
        sig = (cw, chh, m.kind, name, tuple(sorted(trims)), tuple(sorted(st.items())), hot, br.bank if br else -1, phys, picked, real,
               br.last_line if br else None)
        if sig == self._sig:          # 바뀐 것이 없으면 다시 그리지 않음
            return
        self._sig = sig

        s = max(0.5, min(cw / self.BASE_W, chh / self.MIN_H, 1.7))   # 같은 비율로만 확대
        ox = (cw - self.BASE_W * s) / 2

        def X(v):
            return ox + v * s

        def F(n, *style):
            return (FONT_UI, max(7, round(n * s)), *style)

        def MF(n, *style):
            return (FONT_MONO, max(7, round(n * s)), *style)

        cv.delete("all")
        nb = min(br.bank, len(m.banks) - 1) if br else 0
        bank = m.banks[nb]
        c0 = m.first_shown(nb)              # 화면 맨 왼쪽 채널 (X32는 뱅크를 넘기면 함께 넘어감)

        # ---- 머리글: 제목 · 모드 · 뱅크
        hy = 27 * s
        t = cv.create_text(X(self.MARGIN), hy, text=tr("페이더", "Faders"), anchor="w", fill=C["text"], font=F(15, "bold"))
        tx = cv.bbox(t)[2] + 12 * s
        if br is None:
            mode, mc = tr("가상 믹서 · 대기", "Virtual mixer · idle"), C["dim"]
        elif real:
            mode, mc = tr(f"실제 {name} 미러", f"Mirroring the real {name}"), C["green"]
        elif real is False:
            mode, mc = tr("가상 믹서 (믹서 응답 없음)", "Virtual mixer (no answer)"), C["amber"]
        else:
            mode, mc = tr("믹서 확인 중…", "Checking the mixer…"), C["amber"]
        mt = cv.create_text(tx + 12 * s, hy, text=mode, anchor="w", fill=mc, font=F(10, "bold"))
        b = cv.bbox(mt)
        bg_id = rrect(cv, tx, hy - 12 * s, b[2] + 12 * s, hy + 12 * s, 12 * s, fill=shade(mc, -0.78), outline=shade(mc, -0.45))
        cv.tag_lower(bg_id, mt)
        xr = X(self.BASE_W - self.MARGIN)
        bank_left = xr
        for i in reversed(range(len(m.banks))):
            a, z = m.banks[i]
            sel = br is not None and nb == i
            label = tr(f"뱅크 {i + 1}   CH {a}–{z}", f"Bank {i + 1}   CH {a}–{z}") if a != z else tr(f"뱅크 {i + 1}   CH {a}", f"Bank {i + 1}   CH {a}")
            if len(m.banks) > 4:            # X32는 뱅크가 7개라 짧게
                label = tr(f"뱅크 {i + 1}  {a}–{z}", f"Bank {i + 1}  {a}–{z}")
            lt = cv.create_text(xr - 14 * s, hy, text=label, anchor="e", font=F(10, "bold" if sel else "normal"),
                                fill=C["accent_ink"] if sel else C["sub"])
            lb = cv.bbox(lt)
            pid = rrect(cv, lb[0] - 14 * s, hy - 13 * s, xr, hy + 13 * s, 8 * s,
                        fill=C["accent"] if sel else C["card"], outline=C["accent"] if sel else C["line"])
            cv.tag_lower(pid, lt)
            for item in (pid, lt):
                cv.addtag_withtag(f"bank{i}", item)
            cv.tag_bind(f"bank{i}", "<Button-1>", lambda e, i=i: self._pick_bank(i))
            xr = lb[0] - 22 * s
            bank_left = lb[0] - 14 * s
        recent = (br.last_line or "").strip().removeprefix("->").strip() if br else ""
        if recent:
            x_a, x_b = b[2] + 30 * s, bank_left - 16 * s
            if x_b - x_a > 80 * s:
                rt = cv.create_text(x_a, hy, text=tr("최근 조작  ", "Last move  ") + recent, anchor="w", fill=C["accent"], font=F(10))
                while cv.bbox(rt)[2] > x_b and len(recent) > 7:
                    recent = recent[:-2]
                    cv.itemconfigure(rt, text=tr("최근 조작  ", "Last move  ") + recent + "…")
                if cv.bbox(rt)[2] > x_b:      # 자리가 너무 좁으면(뱅크가 많은 X32) 아예 적지 않는다
                    cv.delete(rt)

        # ---- 채널 스트립
        y0 = self.TOP_H * s
        yb = chh - self.LEGEND_H * s - 4 * s
        ft, fb = y0 + 186 * s, yb - 78 * s
        if fb - ft < 60 * s:
            fb = ft + 60 * s

        def fy(v):
            return fb - max(0.0, min(1.0, v)) * (fb - ft)

        # 왼쪽 dB 눈금
        for db, lab in self.TICKS:
            yy = fy(db_to_fader(db) if db is not None else 0.0)
            cv.create_text(X(self.MARGIN + self.SCALE_W - 8), yy, text=lab, anchor="e",
                           fill=C["sub"] if db == 0 else C["dim"], font=MF(8, "bold" if db == 0 else "normal"))

        lw = max(1, round(1.4 * s))
        fixed_x0 = self.MARGIN + self.SCALE_W + NUM_CH * self.STRIP_W + (NUM_CH - 1) * self.GAP + self.LR_GAP
        for i in range(NUM_CH + 3):
            kind = "ch" if i < NUM_CH else ("aux", "fx", "lr")[i - NUM_CH]
            lr = kind == "lr"
            fixed = kind != "ch"
            if fixed:
                k = i - NUM_CH
                x1 = X(fixed_x0 + k * (self.STRIP_W + self.GAP))
                w = (self.LR_W if lr else self.STRIP_W) * s
            else:
                x1 = X(self.MARGIN + self.SCALE_W + i * (self.STRIP_W + self.GAP))
                w = self.STRIP_W * s
            x2, cx = x1 + w, x1 + w / 2
            c = c0 + i
            n2 = f"{c:02d}"
            key = {"ch": f"/ch/{n2}/mix", "aux": "/rtn/aux/mix", "fx": "/rtn/1/mix", "lr": "/lr/mix"}[kind]
            solo_id = {"ch": n2, "aux": m.aux_solo, "fx": m.fx_solo, "lr": None}[kind]
            active = kind == "ch" and br is not None and bank[0] <= c <= bank[1]
            touched = bool(hot) and (hot.startswith(key) or
                                     (solo_id is not None and hot.endswith(f"solosw/{solo_id}")) or
                                     (kind == "ch" and hot.endswith(f"/{n2}/gain")) or (kind == "aux" and hot in m.aux_gain) or
                                     (lr and hot == "/rtn/1/mix/on"))
            tone = {"aux": C["amber"], "fx": C["orange"], "lr": C["purple"]}.get(kind)
            if fixed:
                fill, edge = shade(tone, -0.88), shade(tone, -0.55)
            elif active:
                fill, edge = "#14232a", C["accent2"]
            else:
                fill, edge = "#14171e", C["line"]
            rrect(cv, x1, y0, x2, yb, 10 * s, fill=fill, outline=C["yellow"] if touched else edge,
                  width=max(2, round(2 * s)) if touched else 1)

            # 이름표
            tag_fill = tone if fixed else (C["accent"] if active else "#232836")
            tag_ink = shade(tone, -0.85) if fixed else (C["accent_ink"] if active else C["sub"])
            rrect(cv, x1 + 6 * s, y0 + 8 * s, x2 - 6 * s, y0 + 30 * s, 6 * s, fill=tag_fill, outline="")
            cv.create_text(cx, y0 + 19 * s, text={"ch": f"CH {c}", "aux": "AUX", "fx": "FX1", "lr": "MAIN"}[kind],
                           fill=tag_ink, font=F(10, "bold"))

            # 노브 (채널·AUX·FX1 = 게인, MAIN = 볼륨)
            ky, r = y0 + 62 * s, 16 * s
            if kind in ("lr", "fx"):
                v = float(st[key + "/fader"])
                txt, col, a0, ext, cap = fader_db(v), tone, 225, -270 * v, "VOL"
            elif fixed:
                v = float(st.get(m.aux_gain[0], 0.25))
                txt, col, a0, ext, cap = f"{(trim_db if m is X32 else gain_db)(v):+.1f}", tone, 225, -270 * v, "TRIM" if m is X32 else "GAIN"
            else:
                v = float(st[f"/headamp/{n2}/gain"])
                txt, col, a0, ext, cap = f"{(trim_db if c in trims else gain_db)(v):+.1f}", "#7cc8ff", 225, -270 * v, "TRIM" if c in trims else "GAIN"
            knob_hot = touched and hot.endswith(("/fader",) if kind in ("lr", "fx") else ("/gain", "/trim"))
            rr = r + 5 * s
            cv.create_arc(cx - rr, ky - rr, cx + rr, ky + rr, start=225, extent=-270, style="arc",
                          outline="#262c3a", width=max(2, round(3.5 * s)))
            if abs(ext) > 0.5:
                cv.create_arc(cx - rr, ky - rr, cx + rr, ky + rr, start=a0, extent=ext, style="arc",
                              outline=col, width=max(2, round(3.5 * s)))
            cv.create_oval(cx - r, ky - r, cx + r, ky + r, fill="#262c3a",
                           outline=C["yellow"] if knob_hot else "#363f52", width=lw)
            cv.create_oval(cx - r * 0.7, ky - r * 0.7, cx + r * 0.7, ky + r * 0.7, fill="#1b202b", outline="")
            ang = math.radians(225 - 270 * v)
            cv.create_line(cx + r * 0.2 * math.cos(ang), ky - r * 0.2 * math.sin(ang),
                           cx + r * 0.92 * math.cos(ang), ky - r * 0.92 * math.sin(ang),
                           fill="#ffffff", width=max(2, round(2 * s)), capstyle="round")
            cv.create_text(cx, y0 + 90 * s, text=cap, fill=C["dim"], font=F(7, "bold"))
            cv.create_text(cx, y0 + 103 * s, text=txt, fill=col, font=MF(9, "bold"))

            # S · M · FX 버튼
            def button(yy, label, on, on_fill, on_ink):
                rrect(cv, x1 + 7 * s, yy, x2 - 7 * s, yy + 22 * s, 6 * s,
                      fill=on_fill if on else "#212632", outline="" if on else "#2b3140")
                cv.create_text(cx, yy + 11 * s, text=label, fill=on_ink if on else C["dim"], font=F(9, "bold"))

            muted = int(st[key + "/on"]) == 0
            if solo_id is not None:
                button(y0 + 118 * s, "S", int(st[f"/-stat/solosw/{solo_id}"]) == 1, C["yellow"], "#2b2200")
            if kind == "ch":
                button(y0 + 146 * s, "FX", float(st[f"/ch/{n2}/mix/{FX_BUS}/level"]) > 0, C["orange"], "#2b1500")
            elif kind == "aux":
                button(y0 + 146 * s, "FX", float(st[f"/rtn/aux/mix/{FX_BUS}/level"]) > 0, C["orange"], "#2b1500")
            elif lr:
                button(y0 + 146 * s, "FX ALL", int(st["/rtn/1/mix/on"]) == 1, C["orange"], "#2b1500")
            button(yb - 64 * s, "M", muted, C["red"], "#ffffff")       # 뮤트는 페이더 아래

            # 페이더 (눈금 · 홈 · 레벨 · 손잡이)
            for db, _lab in self.TICKS:
                yy = fy(db_to_fader(db) if db is not None else 0.0)
                tl = 9 * s if db == 0 else 5 * s
                tc = "#4a5468" if db == 0 else "#2a3040"
                cv.create_line(cx - 7 * s - tl, yy, cx - 7 * s, yy, fill=tc)
                cv.create_line(cx + 7 * s, yy, cx + 7 * s + tl, yy, fill=tc)
            rrect(cv, cx - 3.5 * s, ft - 3 * s, cx + 3.5 * s, fb + 3 * s, 3.5 * s, fill="#07090c", outline="#232937")
            f = float(st[key + "/fader"])
            y = fy(f)
            if f > 0:
                cv.create_rectangle(cx - 1.6 * s, y, cx + 1.6 * s, fb, outline="",
                                    fill="#3b4252" if muted else (tone if fixed else C["accent"]))
            unity = abs(f - 0.75) <= 0.006          # 0 dB(기본 볼륨) 위치
            hw, hh = min(w - 16 * s, 40 * s) / 2, 13 * s

            if br:
                strip = {"aux": 5, "fx": 6, "lr": 7}.get(kind, (c - bank[0]) if active else None)
                if strip is not None and br.phys[strip] is not None and not br.picked[strip]:
                    # 튐 방지 대기: 물리 페이더 위치를 투명한 '고스트 손잡이'로 표시
                    gy = fy(br.phys[strip])
                    rrect(cv, cx - hw, gy - hh, cx + hw, gy + hh, 5 * s, fill="", outline="#8592a8",
                          width=lw, dash=(4, 3))
                    cv.create_line(cx - hw + 5 * s, gy, cx + hw - 5 * s, gy, fill="#8592a8", width=lw, dash=(4, 3))

            rrect(cv, cx - hw + 1.5 * s, y - hh + 3 * s, cx + hw + 1.5 * s, y + hh + 3 * s, 5 * s, fill="#05060a", outline="")
            cap_fill = C["mint"] if unity else "#d3d8e1"
            rrect(cv, cx - hw, y - hh, cx + hw, y + hh, 5 * s, fill=cap_fill,
                  outline=shade(cap_fill, -0.25))
            for dy in (-7, -4, 4, 7):
                cv.create_line(cx - hw + 6 * s, y + dy * s, cx + hw - 6 * s, y + dy * s, fill=shade(cap_fill, -0.22))
            cv.create_line(cx - hw + 3 * s, y, cx + hw - 3 * s, y, fill="#0a0c10" if not unity else "#075e55",
                           width=max(2, round(2 * s)))

            # 값 표시
            rrect(cv, x1 + 6 * s, yb - 34 * s, x2 - 6 * s, yb - 10 * s, 6 * s, fill="#0d1016", outline="#232937")
            cv.create_text(cx, yb - 22 * s, text="0.0 dB" if unity else fader_db(f),
                           fill=C["mint"] if unity else (C["dim"] if muted else C["text"]),
                           font=MF(9, "bold"))

        # ---- 아래 안내
        ly = chh - self.LEGEND_H * s / 2 - 2 * s
        lx = X(self.MARGIN + self.SCALE_W)

        def legend(draw_swatch, label):
            nonlocal lx
            draw_swatch(lx, ly)
            t2 = cv.create_text(lx + 24 * s, ly, text=label, anchor="w", fill=C["sub"], font=F(10))
            lx = cv.bbox(t2)[2] + 22 * s

        legend(lambda x, yy: rrect(cv, x, yy - 7 * s, x + 16 * s, yy + 7 * s, 4 * s, fill="#14232a", outline=C["accent2"]),
               tr("SMC-Mixer 1~5번이 조작하는 채널", "Channels on SMC-Mixer strips 1-5"))
        legend(lambda x, yy: rrect(cv, x, yy - 7 * s, x + 16 * s, yy + 7 * s, 4 * s, fill="", outline=C["yellow"], width=2),
               tr("방금 바뀐 채널", "Just changed"))
        legend(lambda x, yy: rrect(cv, x, yy - 6 * s, x + 16 * s, yy + 6 * s, 3 * s, fill="", outline="#8592a8", dash=(3, 2)),
               tr("튐 방지 대기 (물리 페이더 위치)", "On hold (physical fader position)"))
        legend(lambda x, yy: rrect(cv, x, yy - 6 * s, x + 16 * s, yy + 6 * s, 3 * s, fill=C["mint"], outline=""),
               "0 dB")
        cv.create_text(X(self.BASE_W - self.MARGIN), ly, text="SMC 6 = AUX · 7 = FX1 · 8 = MAIN", anchor="e", fill=C["dim"], font=F(10))

    def close(self):
        self.alive = False
        try:
            self.sock.close()
        except Exception:
            pass


class StayAwake:
    """연동 중에는 맥이 이 앱을 느리게 하거나(App Nap) 저절로 잠들지 않게 한다. 연동을 멈추면 원래대로"""

    def __init__(self):
        self.info = self.token = None

    def on(self):
        if self.token is not None or not IS_MAC:
            return
        try:
            from Foundation import NSProcessInfo
            self.info = NSProcessInfo.processInfo()
            # NSActivityUserInitiated | NSActivityLatencyCritical
            self.token = self.info.beginActivityWithOptions_reason_(0x00FFFFFF | 0xFF00000000, "SMC-Mixer link is running")
        except Exception:
            self.token = None

    def off(self):
        if self.token is not None:
            try:
                self.info.endActivity_(self.token)
            except Exception:
                pass
        self.token = None


class App:
    def __init__(self, root):
        self.root = root
        self.inp = None
        self.out = None
        self.bridge = None
        self.osc = None
        self.probe = None
        self._batt_note = None
        self._batt_key = None
        self._live_txt = None
        self.closed = False          # 언어를 바꿔 화면을 새로 만들면 True
        cfg = load_settings()

        root.title(tr(f"이슈타 믹서  v{APP_VERSION}", f"Issuuta Mixer  v{APP_VERSION}"))
        try:   # 창 아이콘 (소스로 실행할 때)
            base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(sys.argv[0])))
            png = os.path.join(base, "SMC-X18.png")
            if not FROZEN and os.path.exists(png):      # 앱으로 만든 것은 앱 자체 아이콘을 쓴다
                root.iconphoto(True, tk.PhotoImage(file=png))
        except Exception:
            pass
        root.configure(bg=C["bg"])
        self._style()
        self._menu()
        self.awake = StayAwake()

        panel_on = bool(cfg.get("panel", True))
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        geo = cfg.get("geometry") or ""
        try:
            gw, gh = (int(v) for v in geo.split("+")[0].split("x"))
        except Exception:
            gw = gh = 0
        if gh < 780 or gw < (1000 if panel_on else SIDEBAR_W):     # 예전(작은) 창 크기 → 새 기본 크기
            gw, gh = min(1500, sw - 40), min(930, sh - 90)
            geo = f"{gw}x{gh}+{(sw - gw) // 2}+{max(28, (sh - gh - 60) // 2)}"   # 아래쪽이 독에 가리지 않게
        root.geometry(geo)
        root.minsize(SIDEBAR_W, min(780, sh - 90))

        # 왼쪽: 컨트롤 패널 / 오른쪽: 페이더(가상 X18 · 미러) 화면
        self.left = tk.Frame(root, bg=C["side"], width=SIDEBAR_W)
        self.left.pack(side="left", fill="y")
        self.left.pack_propagate(False)
        tk.Frame(self.left, bg=C["line"], width=1).pack(side="right", fill="y")
        # 창이 낮으면 왼쪽 패널만 스크롤 (평소에는 활동 기록이 남는 공간을 채움)
        lsc = self._lsc = tk.Canvas(self.left, bg=C["side"], highlightthickness=0, bd=0)
        lsc.pack(fill="both", expand=True)
        L = tk.Frame(lsc, bg=C["side"])
        win = lsc.create_window(0, 0, window=L, anchor="nw")

        def fit(_e=None):
            w, h, need = lsc.winfo_width(), lsc.winfo_height(), L.winfo_reqheight()
            lsc.itemconfigure(win, width=w, height=max(h, need))
            lsc.configure(scrollregion=(0, 0, w, max(h, need)))
            if need <= h:
                lsc.yview_moveto(0)

        def wheel(e):
            if L.winfo_reqheight() <= lsc.winfo_height() or str(e.widget).startswith(str(self.log)):
                return
            if getattr(e, "num", 0) in (4, 5):
                step = -1 if e.num == 4 else 1
            else:
                step = -e.delta
            lsc.yview_scroll(step, "units")

        lsc.bind("<Configure>", fit)
        L.bind("<Configure>", fit)
        self.left.bind("<Enter>", lambda e: (root.bind_all("<MouseWheel>", wheel), root.bind_all("<Button-4>", wheel),
                                             root.bind_all("<Button-5>", wheel)))
        self.left.bind("<Leave>", lambda e: (root.unbind_all("<MouseWheel>"), root.unbind_all("<Button-4>"),
                                             root.unbind_all("<Button-5>")))
        self.right = tk.Frame(root, bg=C["bg"])
        self.right.pack(side="left", fill="both", expand=True)

        # 머리글
        hdr = tk.Frame(L, bg=C["side"])
        hdr.pack(fill="x", padx=18, pady=(14, 10))
        logo = tk.Canvas(hdr, width=40, height=40, bg=C["side"], highlightthickness=0)
        logo.pack(side="left")
        rrect(logo, 1, 1, 39, 39, 10, fill=C["accent"], outline="")
        for k, lvl in enumerate((0.35, 0.75, 0.5)):
            x = 12 + k * 8
            logo.create_line(x, 10, x, 30, fill=C["accent_ink"], width=2)
            yy = 30 - 20 * lvl
            logo.create_rectangle(x - 3.5, yy - 2, x + 3.5, yy + 2, fill=C["accent_ink"], outline="")
        tt = tk.Frame(hdr, bg=C["side"])
        tt.pack(side="left", padx=12)
        tk.Label(tt, text=tr("이슈타 믹서", "Issuuta Mixer"), bg=C["side"], fg=C["text"], font=(FONT_UI, 17, "bold")).pack(anchor="w")
        tk.Label(tt, text="SMC-Mixer  →  XR18 · MR18 · X32", bg=C["side"], fg=C["sub"],
                 font=(FONT_UI, 10)).pack(anchor="w")
        hr = tk.Frame(hdr, bg=C["side"])
        hr.pack(side="right", anchor="n")
        tk.Label(hr, text=f"v{APP_VERSION}", bg=C["card"], fg=C["sub"], font=(FONT_MONO, 9),
                 padx=7, pady=2).pack(anchor="e")
        self.lang = tk.StringVar(value=LANG)
        ls = Segmented(hr, [("ko", "한"), ("en", "EN")], self.lang, self.set_lang, height=26)
        ls.configure(width=70)
        ls.pack(anchor="e", pady=(4, 0))

        # 새 버전 알림 자리 (새 버전이 있을 때만 보인다 — 창을 새로 띄우거나 앞으로 가져오지 않음)
        self.update_found = None
        self.update_bar = tk.Frame(L, bg=C["card"], highlightthickness=1, highlightbackground=C["accent2"])
        self._update_after = hdr
        import threading
        threading.Thread(target=self.check_update, daemon=True).start()

        # 상태 카드
        sc = tk.Frame(L, bg=C["card"], highlightthickness=1, highlightbackground=C["line"])
        sc.pack(fill="x", padx=18, pady=(0, 10))
        top = tk.Frame(sc, bg=C["card"])
        top.pack(fill="x", padx=16, pady=(12, 2))
        self.sdot = tk.Canvas(top, width=14, height=14, bg=C["card"], highlightthickness=0)
        self.sdot.pack(side="left")
        self.stitle = tk.Label(top, text="", bg=C["card"], fg=C["text"], font=(FONT_UI, 16, "bold"))
        self.stitle.pack(side="left", padx=(8, 0))
        self.spath = tk.Label(top, text="", bg=C["card"], fg=C["sub"], font=(FONT_UI, 10), anchor="e")
        self.spath.pack(side="right")
        chips = tk.Frame(sc, bg=C["card"])
        chips.pack(fill="x", padx=16, pady=(8, 0))
        self.chip_ctl, self.chip_x18, self.chip_ql = Chip(chips, tr("컨트롤러", "Controller")), Chip(chips, tr("믹서", "Mixer")), Chip(chips, tr("큐 재생", "Cue app"))
        for k, c in enumerate((self.chip_ctl, self.chip_x18, self.chip_ql)):
            c.grid(row=0, column=k, sticky="ew", padx=(0 if k == 0 else 6, 0))
            chips.columnconfigure(k, weight=1, uniform="chip")
        bt = tk.Frame(sc, bg=C["card"])
        bt.pack(fill="x", padx=16, pady=(10, 0))
        self.bicon = BatteryIcon(bt)
        self.bicon.pack(side="left")
        self.batt = tk.Label(bt, text="", bg=C["card"], fg=C["sub"], font=(FONT_UI, 10), anchor="w",
                             justify="left", wraplength=SIDEBAR_W - 120)
        self.batt.pack(side="left", fill="x", padx=(8, 0))
        tk.Frame(sc, bg=C["card"], height=12).pack(fill="x")

        self.btn = PillButton(L, text=tr("▶   연동 시작", "▶   Start link"), command=self.toggle, bg=C["accent"], fg=C["accent_ink"],
                              height=46, font=(FONT_UI, 14, "bold"), radius=12)
        self.btn.pack(fill="x", padx=18, pady=(0, 12))

        # 연결 설정
        mk = cfg.get("mixer_kind", "auto")
        self.mixer_kind = tk.StringVar(value=mk if mk in ("auto", "xair", "x32") else "auto")
        self._kind = self.mixer_kind.get()
        body = make_card(L, tr("연결", "Connection"))
        body.columnconfigure(1, weight=1)
        tk.Label(body, text=tr("컨트롤러", "Controller"), bg=C["card"], fg=C["sub"], font=(FONT_UI, 11)).grid(row=0, column=0, sticky="w", padx=(0, 12))
        row = tk.Frame(body, bg=C["card"])
        row.grid(row=0, column=1, sticky="ew")
        rb = PillButton(row, text="↻", command=self.refresh_devices, bg="#262c38", fg=C["text"], height=34, width=38,
                        font=(FONT_UI, 15), radius=8)
        rb.pack(side="right", padx=(8, 0))          # 먼저 자리 확보 (맥에서 눌려 보이지 않게)
        self.dev = ttk.Combobox(row, state="readonly", style="Dark.TCombobox", font=(FONT_UI, 12), width=10)
        self.dev.pack(side="left", fill="x", expand=True)
        tk.Label(body, text=tr("믹서", "Mixer"), bg=C["card"], fg=C["sub"], font=(FONT_UI, 11)).grid(row=1, column=0, sticky="w", pady=(8, 0))
        Segmented(body, [("auto", tr("자동", "Auto")), ("xair", "XR18·MR18"), ("x32", "X32")], self.mixer_kind,
                  self.set_mixer_kind, height=32).grid(row=1, column=1, sticky="ew", pady=(8, 0))
        tk.Label(body, text=tr("믹서 IP", "Mixer IP"), bg=C["card"], fg=C["sub"], font=(FONT_UI, 11)).grid(row=2, column=0, sticky="w", pady=(8, 0))
        wrap, self.ip = make_entry(body)
        self.ip.insert(0, cfg.get("ip", "192.168.1.1"))
        wrap.grid(row=2, column=1, sticky="ew", pady=(8, 0))

        # QLab · 화면
        self.qlab_on = tk.BooleanVar(value=bool(cfg.get("qlab", False)))
        self.sim = tk.BooleanVar(value=panel_on)
        self.qlab_front = tk.BooleanVar(value=bool(cfg.get("qlab_front", True)))
        self.front_target = tk.StringVar(value=cfg.get("front_target", "app"))
        global KEY_TARGET
        kt = cfg.get("key_target", "auto")
        if kt not in KEY_TARGET_NAMES:
            kt = "auto"
        KEY_TARGET = kt
        self.key_target = tk.StringVar(value=kt)
        body = make_card(L, tr("큐 프로그램 · 화면", "Cue app · view"))
        setting_row(body, tr("큐 프로그램 연동", "Cue app link"), tr("▶ GO · ■ 일시정지 · ● 전체 정지 · ◀◀ ▶▶ 큐 선택", "▶ GO · ■ pause · ● stop all · ◀◀ ▶▶ pick a cue"), self.qlab_on, self.toggle_qlab)
        ca = cfg.get("cue_app", "qlab")
        self.cue_app = tk.StringVar(value=ca if ca in CUE_APPS else "qlab")
        row = tk.Frame(body, bg=C["card"])
        row.pack(fill="x", pady=(8, 0))
        tk.Label(row, text=tr("프로그램", "App"), bg=C["card"], fg=C["sub"], font=(FONT_UI, 11)).pack(side="left", padx=(0, 12))
        Segmented(row, list(CUE_APPS.items()), self.cue_app,
                  self.set_cue_app, height=32).pack(side="left", fill="x", expand=True)
        row = self.pw_row = tk.Frame(body, bg=C["card"])
        row.pack(fill="x", pady=(8, 0))
        tk.Label(row, text=tr("QLab 암호", "QLab passcode"), bg=C["card"], fg=C["sub"], font=(FONT_UI, 11)).pack(side="left", padx=(0, 12))
        wrap, self.qlab_pw = make_entry(row, show="•")
        self.qlab_pw.insert(0, App._passcode)      # 저장하지 않고, 앱을 켜 둔 동안만 기억
        wrap.pack(side="left", fill="x", expand=True)
        for ev in ("<Return>", "<KP_Enter>", "<FocusOut>"):
            self.qlab_pw.bind(ev, self.passcode_changed, add="+")
        self.pw_sep = tk.Frame(body, bg=C["line"], height=1)
        self.pw_sep.pack(fill="x", pady=10)
        if self.cue_app.get() != "qlab":
            self.pw_row.pack_forget()
        setting_row(body, tr("페이더 화면", "Fader view"), None, self.sim, self.toggle_sim)
        setting_row(body, tr("자동 화면 전환", "Auto-switch window"), None, self.qlab_front, self.toggle_qlab_front, pady=(8, 0))
        row = tk.Frame(body, bg=C["card"])
        row.pack(fill="x", pady=(8, 0))
        tk.Label(row, text=tr("믹서 조작 시", "On mixer moves"), bg=C["card"], fg=C["dim"], font=(FONT_UI, 10)).pack(side="left", padx=(0, 10))
        Segmented(row, [("app", tr("이 앱", "This app")), ("xair", tr("믹서 편집 앱", "Mixer editor"))], self.front_target,
                  self.toggle_qlab_front, height=32).pack(side="left", fill="x", expand=True)

        # ◀ ▶ 방향키를 받을 프로그램
        tk.Frame(body, bg=C["line"], height=1).pack(fill="x", pady=10)
        tk.Label(body, text=tr("◀ ▶ 발표자 도구 컨트롤 (슬라이드 넘김)", "◀ ▶ Presenter control (next/previous slide)"), bg=C["card"], fg=C["text"],
                 font=(FONT_UI, 12, "bold"), anchor="w").pack(fill="x")
        opts = [("auto", tr("자동", "Auto")), ("ppt", "PPT"), ("keynote", "Keynote"), ("canva", "Canva"), ("web", tr("브라우저", "Browser"))]
        Segmented(body, opts, self.key_target, self.set_key_target, height=32).pack(fill="x", pady=(8, 0))

        # 활동 기록
        lh = tk.Frame(L, bg=C["side"])
        lh.pack(fill="x", padx=18, pady=(2, 6))
        tk.Label(lh, text=tr("활동 기록", "Activity log"), bg=C["side"], fg=C["sub"], font=(FONT_UI, 10, "bold")).pack(side="left")
        clr = tk.Label(lh, text=tr("지우기", "Clear"), bg=C["side"], fg=C["dim"], font=(FONT_UI, 10), cursor="hand2")
        clr.pack(side="right")
        clr.bind("<Button-1>", lambda e: self.clear_log())
        lf = tk.Frame(L, bg=C["field"], highlightthickness=1, highlightbackground=C["line"])
        lf.pack(fill="both", expand=True, padx=18, pady=(0, 16))
        self.log = tk.Text(lf, height=5, state="disabled", font=(FONT_MONO, 9), bg=C["field"], fg="#aab3c3",
                           relief="flat", bd=0, padx=10, pady=8, wrap="word", highlightthickness=0,
                           insertbackground=C["text"], selectbackground="#2a3344")
        self.log.pack(fill="both", expand=True)
        self.log.tag_configure("err", foreground="#f87171")
        self.log.tag_configure("ok", foreground=C["accent"])
        self.log.tag_configure("dim", foreground=C["dim"])
        self.write(tr("[안내] 1~5 채널: 노브 게인 · M 뮤트 · S 솔로 · R 리버브 · ■ 0 dB / 6 AUX · 7 FX1 · 8 MAIN / ◀ ▶ 키보드 좌우 · ▲ ▼ 컴퓨터 볼륨 · 뱅크는 화면 위 '뱅크' 칸 클릭", "[Info] Strips 1-5: knob gain · M mute · S solo · R reverb · ■ 0 dB / 6 AUX · 7 FX1 · 8 MAIN / ◀ ▶ arrow keys · ▲ ▼ computer volume · click a 'Bank' box above the faders to change banks"))

        self.set_state("idle")
        self.show_battery()

        # 페이더 화면(가상 X18)은 항상 준비: 믹서가 없으면 가상 믹서, 있으면 미러 화면
        self.fake = FakeX18(self.right, self)
        if not self.sim.get():
            self.toggle_sim()

        self.refresh_devices(prefer=cfg.get("device"))
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        if IS_MAC:
            try:   # ⌘Q · 메뉴의 종료도 블루투스를 정상 해제한 뒤 끝나도록 / Dock 아이콘을 누르면 창을 다시 보여 줌
                root.createcommand("::tk::mac::Quit", self.on_close)
                root.createcommand("::tk::mac::ReopenApplication", lambda: (root.deiconify(), root.lift()))
            except Exception:
                pass
            if "/AppTranslocation/" in sys.executable:
                self.write(tr("⚠ 앱을 '응용 프로그램' 폴더로 옮긴 뒤 다시 열어 주십시오. 지금은 맥이 임시 위치에서 열어 둔 상태라 권한 허용이 저장되지 않을 수 있습니다.",
                              "⚠ Move the app to the Applications folder and open it again. macOS is running it from a temporary place, so permissions may not be remembered."))
        self.poll_log()

    _passcode = ""

    def _menu(self):
        """맥 메뉴 막대: 필요한 것만"""
        m = tk.Menu(self.root)
        if IS_MAC:
            m.add_cascade(menu=tk.Menu(m, name="apple"))
            try:
                self.root.createcommand("tkAboutDialog", lambda: messagebox.showinfo(
                    tr("이슈타 믹서", "Issuuta Mixer") + f" v{APP_VERSION}", "SMC-Mixer → XR18 · MR18 · X32\n© 2026 issuuta · MIT", parent=self.root))
            except Exception:
                pass
        ed = tk.Menu(m, tearoff=0)
        for ko, en, ev, key in (("오려두기", "Cut", "<<Cut>>", "X"), ("복사하기", "Copy", "<<Copy>>", "C"), ("붙여넣기", "Paste", "<<Paste>>", "V")):
            ed.add_command(label=tr(ko, en), accelerator=f"Command-{key}",
                           command=lambda ev=ev: self.root.focus_get() and self.root.focus_get().event_generate(ev))
        m.add_cascade(label=tr("편집", "Edit"), menu=ed)
        self.root.configure(menu=m)

    def _style(self):
        st = ttk.Style(self.root)
        try:
            st.theme_use("clam")
        except Exception:
            pass
        st.configure("Dark.TCombobox", fieldbackground=C["field"], background=C["field"], foreground=C["text"],
                     arrowcolor=C["sub"], bordercolor=C["line"], lightcolor=C["field"], darkcolor=C["field"],
                     selectbackground=C["field"], selectforeground=C["text"], padding=(8, 6), arrowsize=14)
        st.map("Dark.TCombobox",
               fieldbackground=[("readonly", C["field"]), ("disabled", C["side"])],
               foreground=[("disabled", C["dim"])], arrowcolor=[("disabled", C["dim"])],
               bordercolor=[("focus", C["accent"])], background=[("active", "#1c212b")],
               selectbackground=[("readonly", C["field"])], selectforeground=[("readonly", C["text"])])
        self.root.option_add("*TCombobox*Listbox.background", C["card"])
        self.root.option_add("*TCombobox*Listbox.foreground", C["text"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", C["accent"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", C["accent_ink"])
        self.root.option_add("*TCombobox*Listbox.font", (FONT_UI, 12))

    def set_state(self, kind, path=""):
        """상단 상태 표시: idle(대기) / run(연동 중) / busy(연결 중)"""
        title, col = {"idle": (tr("대기 중", "Idle"), "#4a5162"), "run": (tr("연동 중", "Link running"), C["green"]),
                      "busy": (tr("연결 중…", "Connecting…"), C["amber"])}[kind]
        self.sdot.delete("all")
        if kind == "run":
            self.sdot.create_oval(0, 0, 14, 14, fill=shade(col, -0.6), outline="")
        self.sdot.create_oval(3, 3, 11, 11, fill=col, outline="")
        self.stitle.configure(text=title)
        self.spath.configure(text=path)

    def update_indicators(self):
        inp, br, osc = self.inp, self.bridge, self.osc
        if inp is None:
            self.chip_ctl.set("off", tr("연결 안 됨", "Not linked"))
        elif isinstance(inp, BleLink) and not inp.ready.is_set():
            self.chip_ctl.set("wait", tr("연결 중…", "Linking…"))
        else:
            self.chip_ctl.set("ok", tr("블루투스", "Bluetooth") if isinstance(inp, BleLink) else "USB")
        if osc is None:
            self.chip_x18.set("off", tr("대기", "Idle"))
        elif osc.real_ok:
            self.chip_x18.set("ok", tr("연결됨", "Online"))
            path = f"{getattr(self, '_how', '')}  →  {osc.name} {self.ip.get().strip()}"
            if inp is not None and br is not None and path != getattr(self, "_path", None):
                self._path = path
                self.spath.configure(text=path)
        elif osc.real_ok is False:
            self.chip_x18.set("wait", tr("가상 모드", "Virtual"))
        else:
            self.chip_x18.set("wait", tr("확인 중…", "Checking"))
        ql = br.qlab if br is not None else None
        if ql is None:
            self.chip_ql.set("off", tr("대기", "Idle") if (self.qlab_on.get() and br is None) else tr("꺼짐", "Off"))
        elif isinstance(ql, QLabLink) and ql.access in ("badpass", "denied"):
            self.chip_ql.set("err", tr("암호 확인", "Passcode"))
        elif isinstance(ql, QLabLink) and not ql.replying:
            self.chip_ql.set("wait", tr("응답 없음", "No reply"))
        elif isinstance(ql, GoPauseLink) and not ql.running:
            self.chip_ql.set("wait", tr("앱 꺼짐", "Not open"))
        elif ql.playing:
            self.chip_ql.set("ok", tr("재생 중", "Playing"))
        elif ql.paused:
            self.chip_ql.set("wait", tr("일시정지", "Paused"))
        else:
            self.chip_ql.set("ok", tr("연결됨", "Online") if isinstance(ql, QLabLink) else tr("켜짐", "On"))

    def refresh_devices(self, prefer=None):
        if prefer in (BT_LABEL.ko, BT_LABEL.en):      # 다른 언어로 저장된 이름도 알아봄
            prefer = str(BT_LABEL)
        try:
            names = list(midi(mido.get_input_names))
        except Exception as e:
            names = []
            self.write(tr(f"⚠ USB 컨트롤러 목록을 읽지 못함: {e}", f"⚠ Could not list USB controllers: {e}"))
        names.append(str(BT_LABEL))
        self.dev["values"] = names
        pick = None
        for n in names:
            if prefer and n == prefer:
                pick = n
                break
            if pick is None and "smc" in n.lower() and n != str(BT_LABEL):
                pick = n
        if pick:
            self.dev.set(pick)
        else:
            self.dev.set(str(BT_LABEL))
            self.write(tr("USB로 연결된 SMC-Mixer가 없어 블루투스를 선택했습니다.", "No SMC-Mixer on USB, so Bluetooth is selected."))

    # ---- 믹서 기종
    def set_mixer_kind(self):
        """자동(답하는 믹서) · XR18/MR18 · X32/M32. 연동 중에는 바꾸지 않는다"""
        v = self.mixer_kind.get()
        if v == self._kind:
            return
        if self.inp is not None:
            self.mixer_kind.set(self._kind)
            self.write(tr("[안내] 연동 중에는 믹서 기종을 바꿀 수 없습니다. 먼저 연동을 중지하십시오.",
                          "[Info] The mixer type can't be changed while the link is running. Stop the link first."))
            return
        self._kind = v
        save_settings({"mixer_kind": v})
        self.fake.set_model(MODELS.get(v, XAIR))

    # ---- 화면 언어
    def set_lang(self):
        """한국어 ↔ 영어. 연동 중에는 바꾸지 않는다 (공연 중에 화면이 다시 그려지지 않게)"""
        global LANG
        v = self.lang.get()
        if v == LANG:
            return
        if self.inp is not None:
            self.lang.set(LANG)
            self.write(tr("[안내] 연동 중에는 언어를 바꿀 수 없습니다. 먼저 연동을 중지하십시오.",
                          "[Info] The language can't be changed while the link is running. Stop the link first."))
            return
        save_settings({"lang": v, "geometry": self.root.geometry(), "ip": self.ip.get().strip(),
                       "device": self.dev.get(), "qlab": bool(self.qlab_on.get())})
        App._passcode = self.qlab_pw.get().strip()
        LANG = v
        self.root.after_idle(self._rebuild)

    def _rebuild(self):
        """창은 그대로 두고 안의 내용만 새 언어로 다시 만든다"""
        root = self.root
        self.closed = True
        self.fake.close()
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            root.unbind_all(ev)
        for w in root.winfo_children():
            w.destroy()
        App(root)

    # ---- 새 버전 알림
    def check_update(self):
        """(별도 스레드) 새 버전이 있으면 결과만 남긴다. 화면은 poll_log가 그린다"""
        self.update_found = newer_release(fetch_releases())

    def show_update(self, ver, url):
        bar = self.update_bar
        tk.Label(bar, text=tr(f"새 버전이 있습니다 · {ver}", f"New version available · {ver}"), bg=C["card"], fg=C["text"],
                 font=(FONT_UI, 11, "bold")).pack(side="left", padx=(14, 0), pady=8)
        close = tk.Label(bar, text="✕", bg=C["card"], fg=C["dim"], font=(FONT_UI, 11), cursor="hand2")
        close.pack(side="right", padx=(8, 12))
        close.bind("<Button-1>", lambda e: bar.pack_forget())
        PillButton(bar, text=tr("받기", "Get it"), command=lambda: self.open_update(url), bg=C["accent2"], fg="#ffffff",
                   height=28, width=64, font=(FONT_UI, 11, "bold"), radius=8).pack(side="right", pady=6)
        bar.pack(fill="x", padx=18, pady=(0, 10), after=self._update_after)

    def open_update(self, url):
        """받기: 브라우저로 내려받는다. 연동 중에는 브라우저가 앞을 가리지 않게 열지 않는다"""
        if self.inp is not None:
            self.write(tr("[안내] 연동을 중지한 뒤 받기를 누르십시오 (연동 중에는 브라우저를 열지 않습니다)", "[Info] Stop the link first, then press Get it (the browser stays closed while the link is running)"))
            return
        try:
            import webbrowser
            webbrowser.open(url)
            self.write(tr("[안내] 브라우저에서 새 버전을 내려받습니다. 이 프로그램은 그대로 계속 쓸 수 있습니다", "[Info] Your browser is downloading the new version. You can keep using this app as it is"))
        except Exception:
            self.write(tr(f"[안내] 새 버전 받는 곳: {url}", f"[Info] Get the new version here: {url}"))

    def clear_log(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    def write(self, line):
        low = line.lower()
        bad = ("실패", "오류", "⚠", "없음") if LANG == "ko" else \
              ("failed", "error", "⚠", "could not", "not found", "no answer", "timed out")
        good = ("연동 시작", "완료", "켜짐", "연결됨") if LANG == "ko" else \
               ("link started", "complete", "turned on", "connected")
        tag = ("err" if any(k in low for k in bad) else
               "ok" if any(k in low for k in good) else
               "dim" if line.startswith("[") else ())
        self.log.configure(state="normal")
        self.log.insert("end", line + "\n", tag)
        lines = int(self.log.index("end-1c").split(".")[0])
        if lines > 300:
            self.log.delete("1.0", f"{lines - 300}.0")
        self.log.see("end")
        self.log.configure(state="disabled")

    def apply_front(self, target):
        """큐 버튼 → QLab, 믹서 조작 → X-AIR Edit(실행 중이면) 또는 이 프로그램을 맨 앞으로 (송출 화면은 피함)"""
        if not self.qlab_front.get() or not IS_MAC:
            return
        if target == "qlab":
            if self.bridge is not None and isinstance(self.bridge.qlab, QLabLink):
                def job():
                    a = mac_find_qlab()
                    if a is not None:
                        mac_bring_control(a)
                mac_worker().front(job)
            return                                        # GoPause는 키를 보낼 때 스스로 앞으로 나온다
        if target != "app" and self.front_target.get() == "xair":
            def job():
                a = mac_find_app(lambda x: is_xair(x, self.fake.view[0].kind)) or mac_find_app(is_xair)
                if a is not None:
                    mac_bring_control(a)
                else:
                    self.want_self_front = True           # X-AIR Edit이 꺼져 있으면 이 앱 (화면은 poll_log가 처리)
            mac_worker().front(job)
            return
        self.front_self()

    want_self_front = False

    def front_self(self):
        """이 프로그램 창을 (송출 화면 밖에서) 맨 앞으로"""
        root = self.root
        a = front_app()
        if a is not None and a.processIdentifier() == os.getpid() and str(root.state()) == "normal":
            return                                        # 이미 맨 앞
        shows, displays = mac_shows()
        if shows:
            me = (root.winfo_rootx(), root.winfo_rooty(), root.winfo_width(), root.winfo_height())
            if display_of(me, displays) in shows:
                safe = pick_safe(displays, shows)
                if safe is None:
                    warn_one_display()
                else:
                    _d, (sx, sy, sw, sh), _b, _m = safe
                    root.geometry(f"{int(min(me[2], sw - 40))}x{int(min(me[3], sh - 90))}{int(sx + 20):+d}{int(sy + 30):+d}")
                    root.update_idletasks()
        root.deiconify()
        root.lift()

        def job():
            import subprocess
            from AppKit import NSRunningApplication
            me = NSRunningApplication.currentApplication()
            if FROZEN and me.bundleURL() is not None:
                subprocess.run(["/usr/bin/open", str(me.bundleURL().path())], stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
            else:
                me.activateWithOptions_(3)
        mac_worker().front(job)

    def usb_plugged(self):
        """블루투스로 쓰는 중에도 USB 케이블이 꽂혀 있는지 (5초마다 확인) — 꽂혀 있으면 충전 중"""
        import time as _t
        now = _t.time()
        if now - getattr(self, "_usb_t", 0) > 5:
            self._usb_t = now
            try:
                self._usb = any("smc" in n.lower() and "bluetooth" not in n.lower() and "ble" not in n.lower()
                                for n in midi(mido.get_input_names))
            except Exception:
                self._usb = False
        return getattr(self, "_usb", False)

    def show_battery(self):
        """배터리 표시: 블루투스 연결이면 직접, 유선이면 블루투스로 잠깐 읽은 값"""
        link = self.inp if isinstance(self.inp, BleLink) else None
        pct, charging = None, False
        if self.bridge is None and link is None:
            txt = tr("배터리 · 연동을 시작하면 표시됩니다", "Battery · shown once the link is running")
        elif link is not None:
            pct = link.battery
            charging = pct is not None and self.usb_plugged()
            txt = (tr(f"배터리 {pct}%  ·  충전 중", f"Battery {pct}%  ·  charging") if charging else
                   tr(f"배터리 {pct}%  ·  블루투스 연결", f"Battery {pct}%  ·  over Bluetooth") if pct is not None else
                   tr("배터리 · 이 기기는 배터리 정보를 알려 주지 않음", "Battery · this device does not report its battery") if link.battery_supported is False else
                   tr("배터리 · 확인 중…", "Battery · checking…"))
        else:
            charging = True
            short = {tr("SMC-Mixer 블루투스(BT)가 꺼져 있어 확인 불가", "SMC-Mixer Bluetooth (BT) is off, cannot check"): tr("BT 꺼짐 · 확인 불가", "BT off · cannot check"),
                     tr("이 기기는 배터리 정보를 알려 주지 않음", "this device does not report its battery"): tr("기기가 잔량 정보 미지원", "level not reported"),
                     tr("블루투스 부품(bleak) 없음", "no Bluetooth part (bleak)"): tr("블루투스 부품 없음", "no Bluetooth part"),
                     tr("확인 중…", "checking…"): tr("확인 중…", "checking…")}
            if self.probe is not None:
                pct = self.probe.battery
                txt = (tr(f"배터리 {pct}%  ·  USB 충전 중", f"Battery {pct}%  ·  charging over USB") if pct is not None else
                       tr(f"배터리 · {short.get(self.probe.status, self.probe.status)}  ·  USB 충전 중", f"Battery · {short.get(self.probe.status, self.probe.status)}  ·  charging over USB"))
            else:
                txt = tr(f"배터리 · {self._batt_note or '확인 불가'}  ·  USB 충전 중", f"Battery · {self._batt_note or 'cannot check'}  ·  charging over USB")
        key = (pct, charging, txt)
        if key == self._batt_key:
            return
        self._batt_key = key
        self.bicon.set(pct, charging)
        low = pct is not None and pct <= 20 and not charging
        self.batt.configure(text=txt, fg=C["red"] if low else (C["text"] if pct is not None else C["sub"]))

    def poll_log(self):
        if self.closed:
            return
        br0 = self.bridge
        # 화면 자동 전환: 컨트롤러를 조작할 때마다 확인해서, 그 화면이 맨 앞이 아니면 다시 가져옴
        # (슬라이드 넘김 등으로 다른 창이 앞에 와 있어도 다음 조작 때 제대로 돌아옴)
        if br0 is not None and br0.want_front and br0.front_seq != getattr(self, "_front_seq", 0):
            import time as _t
            self._front_seq = br0.front_seq
            now = _t.monotonic()
            changed = br0.want_front != getattr(self, "_front", None)
            if changed or now - getattr(self, "_front_t", 0.0) > 0.4:      # 같은 화면이면 0.4초에 한 번만 확인
                self._front, self._front_t = br0.want_front, now
                try:
                    self.apply_front(self._front)
                except Exception:
                    pass
        if self.want_self_front:
            self.want_self_front = False
            try:
                self.front_self()
            except Exception:
                pass
        if self.update_found:
            found, self.update_found = self.update_found, None
            try:
                self.show_update(*found)
            except Exception:
                pass
        self.show_battery()
        self.update_indicators()
        br = self.bridge
        osc0 = getattr(self, "osc", None)
        if osc0 is not None and getattr(osc0, "found_ip", None):
            ip, osc0.found_ip = osc0.found_ip, None
            try:
                st = str(self.ip.cget("state"))
                self.ip.configure(state="normal")
                self.ip.delete(0, "end")
                self.ip.insert(0, ip)
                self.ip.configure(state=st)
                save_settings({"ip": ip})
            except Exception:
                pass
        if br is not None:
            try:
                br.sync_fader_leds()
            except Exception:
                pass
        if IS_MAC:
            self._ft = getattr(self, "_ft", 0) + 1
            if self._ft % 4 == 0:
                mac_track_front()
            if self._ft % 20 == 0 and br is not None and isinstance(br.qlab, GoPauseLink):
                try:
                    br.qlab.running = br.qlab.find() is not None
                except Exception:
                    pass
        if br is not None and br.vol_show is not None:
            lv, br.vol_show = br.vol_show, None
            if getattr(self, "_vol_hud", None) is None:
                self._vol_hud = VolumeHUD(self.root)
            self._vol_hud.show(lv)
        if br is not None and br.last_line and br.last_line != self._live_txt:
            self._live_txt = br.last_line
            if not self.sim.get():          # 페이더 화면이 꺼져 있으면 기록 창에 표시
                self.write("· " + br.last_line.strip())
        try:
            while True:
                self.write(LOG.get_nowait())
        except queue.Empty:
            pass
        self.root.after(100, self.poll_log)

    def toggle(self):
        if self.inp:
            self.stop()
        else:
            self.start()

    def toggle_sim(self):
        """오른쪽 페이더 화면 보이기/숨기기"""
        if self.sim.get():
            if not self.right.winfo_ismapped():
                self.right.pack(side="left", fill="both", expand=True)
                if self.root.winfo_width() < 900:
                    self.root.geometry(f"{min(1500, self.root.winfo_screenwidth() - 40)}x{self.root.winfo_height()}")
            self.fake.visible = True
            if getattr(self, "osc", None):
                self.seed_fake()
        else:
            self.right.pack_forget()
            self.fake.visible = False
            self.root.geometry(f"{SIDEBAR_W}x{self.root.winfo_height()}")
        cfg = load_settings()
        cfg["panel"] = bool(self.sim.get())
        save_settings(cfg)

    def seed_fake(self):
        """가상 화면을 실제 X18(또는 알고 있는) 현재 값으로 맞춤"""
        import threading
        fake, osc, br = self.fake, getattr(self, "osc", None), self.bridge
        if not (fake and osc):
            return

        def run():
            if osc.real_ok:
                for key in list(fake.state):
                    v = osc.real.query(key, timeout=0.25)
                    if v is not None:
                        fake.state[key] = v
                print(tr("페이더 화면을 실제 믹서 값으로 맞췄습니다.", "The fader view now shows the real mixer's values."))
            elif br:
                m = br.m
                for c in range(1, m.n + 1):
                    fake.state[f"/ch/{c:02d}/mix/on"] = 0 if br.mute[c - 1] else 1
                    fake.state[f"/-stat/solosw/{c:02d}"] = 1 if br.solo[c - 1] else 0
                    if br.gain[c - 1] is not None:
                        fake.state[f"/headamp/{c:02d}/gain"] = br.gain[c - 1]
                    if br.fx_level[c - 1] is not None:
                        fake.state[f"/ch/{c:02d}/mix/{FX_BUS}/level"] = br.fx_level[c - 1]
                fake.state["/rtn/1/mix/on"] = 1 if br.fx_rtn_on else 0
                fake.state["/lr/mix/on"] = 0 if br.lr_mute else 1
                fake.state["/lr/mix/pan"] = br.lr_bal
                fake.state["/rtn/aux/mix/on"] = 0 if br.aux_mute else 1
                fake.state["/rtn/aux/mix/pan"] = br.aux_bal
                fake.state["/rtn/1/mix/pan"] = br.fxr_bal
                if br.aux_trim is not None:
                    fake.state[m.aux_gain[0]] = br.aux_trim
                fake.state[f"/-stat/solosw/{m.aux_solo}"] = 1 if br.aux_solo else 0
                fake.state[f"/-stat/solosw/{m.fx_solo}"] = 1 if br.fxr_solo else 0
                if br.aux_fx is not None:
                    fake.state[f"/rtn/aux/mix/{FX_BUS}/level"] = br.aux_fx
        threading.Thread(target=run, daemon=True).start()

    def set_key_target(self):
        global KEY_TARGET
        KEY_TARGET = self.key_target.get()
        cfg = load_settings()
        cfg["key_target"] = KEY_TARGET
        save_settings(cfg)
        self.write(tr(f"◀ ▶ 컨트롤 대상: {KEY_TARGET_NAMES[KEY_TARGET]}", f"◀ ▶ control: {KEY_TARGET_NAMES[KEY_TARGET]}")
                   + (tr(" (이 앱 말고 직전에 쓰던 프로그램)", " (the app you used just before this one)") if KEY_TARGET == "auto"
                      else tr(" — 버튼을 누르면 그 프로그램의 발표자 도구 창이 앞으로 옵니다", " — pressing the buttons brings that app's presenter window to the front")))

    def toggle_qlab_front(self):
        cfg = load_settings()
        cfg["qlab_front"] = bool(self.qlab_front.get())
        cfg["front_target"] = self.front_target.get()
        save_settings(cfg)

    def set_cue_app(self):
        """큐 프로그램(QLab / GoPause) 바꾸기 — 연동 중이면 바로 갈아 끼움"""
        try:
            if self.cue_app.get() == "qlab":
                self.pw_row.pack(fill="x", pady=(8, 0), before=self.pw_sep)
            else:
                self.pw_row.pack_forget()
        except Exception:
            pass
        cfg = load_settings()
        cfg["cue_app"] = self.cue_app.get()
        save_settings(cfg)
        br = self.bridge
        if br is not None and br.qlab is not None:
            self.drop_cue()
            self.toggle_qlab()
        else:
            self.write(tr(f"큐 프로그램: {CUE_APPS[self.cue_app.get()]}", f"Cue app: {CUE_APPS[self.cue_app.get()]}"))

    def drop_cue(self):
        br = self.bridge
        q, br.qlab = br.qlab, None
        q.close()
        br.led(NOTE_QL_PAUSE, False)
        br.led(NOTE_QL_STOPALL, False)

    def passcode_changed(self, _e=None):
        """QLab 암호를 고치면 연동 중에도 바로 새 암호로 다시 연결"""
        App._passcode = self.qlab_pw.get().strip()
        br = self.bridge
        if br is not None and isinstance(br.qlab, QLabLink) and br.qlab.passcode != App._passcode:
            self.drop_cue()
            self.toggle_qlab()

    def toggle_qlab(self):
        """큐 프로그램 연동 켜기/끄기 (연동 중에도 가능)"""
        br = self.bridge
        if br is None:
            return
        if self.qlab_on.get():
            if br.qlab is None:
                if self.cue_app.get() == "gopause":
                    br.qlab = GoPauseLink(bridge=br, on_playing=br.on_qlab_playing)
                    self.write(tr("GoPause 연동 켜짐 → 버튼을 누르면 GoPause가 앞으로 오고 키(Space·Esc·↑↓·P)가 전달됩니다", "GoPause link turned on → the buttons bring GoPause to the front and send keys (Space, Esc, ↑↓, P)"))
                    if IS_MAC and not ax_trusted(prompt=True):       # 공연 중이 아니라 켤 때 미리 알려 줌
                        self.write(tr(f"⚠ GoPause를 조작하려면 시스템 설정 > 개인정보 보호 및 보안 > 손쉬운 사용에서 '{APP_NAME}'을 켜 주십시오. 켠 뒤에도 안 되면 앱을 다시 여십시오.",
                                      f"⚠ To control GoPause, turn on '{APP_NAME}' in System Settings > Privacy & Security > Accessibility. If it still does not work, reopen the app."))
                else:
                    App._passcode = self.qlab_pw.get().strip()
                    br.qlab = QLabLink(passcode=App._passcode, on_playing=br.on_qlab_playing)
                    self.write(tr(f"QLab 연동 켜짐 → 이 맥의 QLab (포트 {QLAB_PORT})", f"QLab link turned on → QLab on this Mac (port {QLAB_PORT})"))
        elif br.qlab is not None:
            self.drop_cue()
            self.write(tr("큐 프로그램 연동 꺼짐", "Cue app link off"))
        cfg = load_settings()
        cfg["qlab"] = bool(self.qlab_on.get())
        save_settings(cfg)

    def make_osc(self, ip):
        osc = TeeOsc(ip, self.mixer_kind.get())
        if self.fake:
            osc.set_fake(self.fake.port)
            self.fake.set_model(osc.model)
        return osc

    def make_bridge(self, osc, out):
        br = Bridge(osc, out)
        br.on_model = self.fake.set_model
        return br

    def start(self):
        name = self.dev.get()
        ip = self.ip.get().strip()
        if not name:
            self.write(tr("컨트롤러를 선택하십시오.", "Choose a controller."))
            return
        if not ip:
            self.write(tr("믹서 IP를 입력하십시오.", "Enter the mixer IP."))
            return
        if name == str(BT_LABEL):
            self.start_ble(ip)
            return
        try:
            osc = self.make_osc(ip)
            self.osc = osc
            base = name.lower().split()[0] if name.split() else name.lower()
            out_name = next((o for o in midi(mido.get_output_names) if base in o.lower()), None)
            self.out = midi(mido.open_output, out_name) if out_name else None
            self.bridge = self.make_bridge(osc, self.out)
            self.inp = midi(mido.open_input, name, callback=self.on_midi)
        except Exception as e:
            self.write(tr(f"시작 실패: {e}", f"Could not start: {e}"))
            self.stop()
            return
        save_settings({"ip": ip, "device": name, "qlab": bool(self.qlab_on.get()),
                       "qlab_front": bool(self.qlab_front.get())})
        self.toggle_qlab()
        self.write(tr(f"연동 시작: {name} → 믹서 {ip}", f"Link started: {name} → mixer {ip}"))
        if IS_MAC:
            try:
                import bleak  # noqa: F401
                self.probe = BatteryProbe()
                self.write(tr("배터리 확인: 블루투스로 2분마다 잔량을 읽습니다 (SMC-Mixer BT가 켜져 있어야 함)", "Battery check: reading the level over Bluetooth every 2 minutes (SMC-Mixer BT must be on)"))
            except Exception:
                self._batt_note = tr("블루투스 부품 없음", "no Bluetooth part")
        if self.out:
            self.write(tr(f"SMC-Mixer로 보내는 신호(LED용) 연결됨: {out_name}", f"Output to the SMC-Mixer (for its lights) connected: {out_name}"))
        else:
            outs = midi(mido.get_output_names)
            self.write(tr(f"⚠ SMC-Mixer로 보내는 신호(LED용) 포트를 찾지 못함 — 출력 목록: {outs}", f"⚠ No output port to the SMC-Mixer (for its lights) — available outputs: {outs}"))
        self.sync_later()
        self.set_running(ip, "USB")

    def set_running(self, ip, how):
        self._front = None
        self.awake.on()
        self.btn.configure(text=tr("■   연동 중지", "■   Stop link"), bg=C["red"], fg="#ffffff")
        self._how, self._path = how, None
        self.set_state("run", f"{how}  →  {ip}")
        self.dev.configure(state="disabled")
        self.ip.configure(state="disabled")

    def start_ble(self, ip):
        self.btn.configure(text=tr("블루투스 연결 중…", "Connecting over Bluetooth…"), state="disabled")
        self.set_state("busy", tr("SMC-Mixer 찾는 중", "looking for SMC-Mixer"))
        self.write(tr("블루투스: SMC-Mixer의 BT 버튼이 깜박이는지 확인하십시오", "Bluetooth: check that the BT button on the SMC-Mixer is blinking"))
        self.root.update()
        try:
            self.inp = BleLink(self.on_midi)
        except Exception as e:
            self.write(tr(f"블루투스 시작 실패: {e}", f"Bluetooth could not start: {e}"))
            self.btn.configure(state="normal")
            self.stop()
            return
        self.wait_ble(ip)

    def wait_ble(self, ip):
        link = self.inp
        if link is None:
            return
        if not link.ready.is_set():
            self.root.after(200, lambda: self.wait_ble(ip))
            return
        self.btn.configure(state="normal")
        if link.error:
            self.write(tr(f"블루투스 연결 실패: {link.error}", f"Bluetooth connection failed: {link.error}"))
            if "DENIED" in str(link.error) or "privacy" in str(link.error).lower():
                self.write(tr(f"⚠ 맥이 이 앱의 블루투스 사용을 막고 있습니다 → 시스템 설정 > 개인정보 보호 및 보안 > "
                              f"Bluetooth에서 '{APP_NAME}'을 켠 뒤 앱을 다시 열어 주십시오.",
                              f"⚠ macOS is blocking Bluetooth for this app → System Settings > Privacy & Security > "
                              f"Bluetooth, turn on '{APP_NAME}', then reopen the app."))
            self.stop()
            return
        self.out = None
        self.osc = self.make_osc(ip)
        self.bridge = self.make_bridge(self.osc, link)
        save_settings({"ip": ip, "device": str(BT_LABEL), "qlab": bool(self.qlab_on.get()),
                       "qlab_front": bool(self.qlab_front.get())})
        self.toggle_qlab()
        self.write(tr(f"연동 시작: {link.name} (블루투스) → 믹서 {ip}", f"Link started: {link.name} (Bluetooth) → mixer {ip}"))
        self.sync_later()
        self.set_running(ip, tr("블루투스", "Bluetooth"))

    def sync_later(self):
        import threading
        br = self.bridge

        def run():
            try:
                br.sync()
                if self.bridge is not br:
                    return
                br.refresh_leds()
                if self.fake and getattr(self, "osc", None) and self.osc.real_ok:
                    self.seed_fake()
                self.wait_mixer(br)
            except Exception as e:
                print(tr(f"상태 동기화 오류: {e}", f"State sync error: {e}"))
        threading.Thread(target=run, daemon=True).start()

    def wait_mixer(self, br):
        """(별도 스레드) 믹서를 못 찾았으면 조용히 계속 찾다가, 나타나면 현재 상태를 읽고 이어 준다.
        맥이 '로컬 네트워크' 허용을 묻는 동안 첫 확인이 실패하거나, Wi-Fi를 나중에 바꿔도 다시 시작할 필요가 없다."""
        import time as _t
        k = 0
        while self.bridge is br and br.osc.real_ok is False:
            _t.sleep(3)
            k += 1
            if self.bridge is not br:
                return
            try:
                if not br.osc.ask(0.5) and not (k % 4 == 0 and any(m[3] in br.osc.kinds() for m in find_x18())):
                    continue
                br.sync()
                if br.osc.real_ok:
                    br.refresh_leds()
                    self.seed_fake()
            except Exception:
                pass

    def on_midi(self, msg):
        if not self.bridge:
            return
        try:
            self.bridge.handle(msg)
        except Exception as e:
            LOG.put(tr(f"오류: {e}", f"Error: {e}"))

    def stop(self):
        if getattr(self, "probe", None) is not None:
            self.probe.close()
            self.probe = None
        self._batt_note = None
        for p in (self.inp, self.out):
            try:
                if p:
                    midi(p.close)
            except Exception:
                pass
        if self.inp:
            self.write(tr("연동 중지", "Link stopped"))
        if getattr(self, "osc", None):
            self.osc.close()
            self.osc = None
        if self.bridge is not None and self.bridge.qlab is not None:
            self.bridge.qlab.close()
        self.inp = self.out = self.bridge = None
        self.awake.off()
        self.btn.configure(text=tr("▶   연동 시작", "▶   Start link"), bg=C["accent"], fg=C["accent_ink"], state="normal")
        self.set_state("idle")
        self.dev.configure(state="readonly")
        self.ip.configure(state="normal")

    def on_close(self):
        try:
            save_settings({"geometry": self.root.geometry()})
        except Exception:
            pass
        self.stop()
        if self.fake:
            self.fake.close()
        self.root.destroy()


if __name__ == "__main__":
    try:
        root = tk.Tk()
        App(root)
        root.mainloop()
    except Exception:
        fatal(tr("실행 중 오류가 발생했습니다.\n\n", "An error occurred while the app was running.\n\n") + traceback.format_exc())

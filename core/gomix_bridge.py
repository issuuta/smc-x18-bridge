# -*- coding: utf-8 -*-
"""GoMix 동작부 (윈도우용·맥용이 함께 쓴다)

Desk   = 믹서의 지금 상태 하나. 컨트롤러가 여러 대여도 하나만 있고, 믹서에서 바뀐 값도 여기로 들어온다.
Bridge = 컨트롤러 한 대. 만진 것을 Desk와 믹서에 반영하고, 불과 모터 페이더로 상태를 돌려준다."""
import time

import mido

import gomix_surface as surface
from gomix_mixers import MODELS, XAIR, db_to_v

MAX_CH = 64
FX_BUS = "07"          # 앱 안에서 쓰는 리버브 보내기 번호
FX_DEFAULT = 0.5       # 처음 켤 때 리버브 보내기 양 (약 -10dB)
FINE_RATIO = 0.25      # 정밀 모드에서 페이더 움직임 반영 비율
TRIM_STEP = 0.5 / 36   # 트림(±18 dB) 한 칸 = 0.5 dB
CUE_NOTES = {"cue_prev": 91, "cue_next": 92, "pause": 93, "go": 94, "stop_all": 95}
CUE_JOBS = {n: j for j, n in CUE_NOTES.items()}


def tr(ko, en):          # 앱이 켜질 때 앱의 tr로 바뀐다
    return ko


class Both:
    """한국어·영어를 함께 가진 글: 보여 줄 때 지금 언어로 바뀐다"""

    def __init__(self, ko, en):
        self.ko, self.en = ko, en

    def __str__(self):
        return tr(self.ko, self.en)


def fader_db(v):
    """0~1 → dB 글자"""
    if v <= 0:
        return "-∞"
    db = v * 40 - 30 if v >= 0.5 else v * 80 - 50 if v >= 0.25 else v * 160 - 70 if v >= 0.0625 else v * 480 - 90
    return f"{db:+.1f}"


class Desk:
    """믹서의 지금 상태"""
    slides = True                             # 프리젠테이션 연동. 끄면 ◀ ▶가 키를 보내지도 창을 꺼내지도 않는다

    def __init__(self, osc):
        self.osc, self.m = osc, getattr(osc, "model", XAIR)
        self.bridges = []
        self.on_model = None
        self.mute = [False] * MAX_CH          # True = 뮤트됨
        self.solo = [False] * MAX_CH
        self.gain = [None] * MAX_CH           # 0~1 (None = 아직 모름)
        self.fader = [None] * MAX_CH          # 믹서의 실제 페이더 값
        self.fx_level = [None] * MAX_CH       # 리버브 보내기 양 (0 = 꺼짐)
        self.fx_saved = [FX_DEFAULT] * MAX_CH
        self.lr_mute, self.lr_bal, self.lr_fader = False, 0.5, None
        self.fx_rtn_on = True                 # 리버브 리턴 켜짐
        self.fx_snapshot = []                 # 전체 끌 때 켜져 있던 채널 기억
        self.aux_fader, self.aux_mute, self.aux_bal, self.aux_trim = None, False, 0.5, None
        self.aux_solo, self.aux_fx, self.aux_fx_saved = False, None, FX_DEFAULT
        self.fxr_fader, self.fxr_bal, self.fxr_solo, self.fxr_trim = None, 0.5, False, None
        self.ready = False                    # 믹서의 현재 상태를 읽은 뒤에 True (그 전에는 페이더를 반영하지 않음)
        self.qlab = None                      # 큐 프로그램 (연동 켜졌을 때)
        self.want_front = None                # "qlab" / "mixer" / "app": 화면 자동 전환용 (마지막 요청)
        self.front_seq = 0                    # 조작할 때마다 1씩 증가
        self.last_line = ""
        self.vol_show = None
        self._mix_t = self._mix_from = self._other_t = 0.0

    def front(self, kind):
        """방금 만진 것의 화면을 앞으로 달라고 한다. 페이더를 계속 움직이는 중에 큐나 슬라이드를 누르면 그 화면이 남고,
        손을 뗐다가 다시 만질 때 바뀐다 (두 창이 번갈아 나오지 않게)"""
        now = time.monotonic()
        if kind == "mixer":
            if now - self._mix_t > 0.7:
                self._mix_from = now
            self._mix_t = now
            if self._mix_from <= self._other_t:
                return
        else:
            self._other_t = now
        self.want_front = kind
        self.front_seq += 1

    def set_model(self, m):
        self.m = m
        for b in self.bridges:
            b.fit_model()
        if self.on_model:
            self.on_model(m)

    def follow(self, but=None):
        """상태가 바뀌었을 때: 다른 컨트롤러들의 불과 페이더를 맞춘다"""
        for b in list(self.bridges):
            if b is not but:
                b.follow()

    def apply(self, address, value):
        """믹서(또는 다른 앱)에서 바뀐 값을 받아들인다 → 아는 주소면 True"""
        p = address.split("/")
        m = self.m
        try:
            if p[1] == "ch":
                i = int(p[2]) - 1
                if p[-1] == "fader":
                    self.fader[i] = float(value)
                elif p[-1] == "on" and p[-2] == "mix":
                    self.mute[i] = int(value) == 0
                elif p[-1] == "level" and p[-2] == FX_BUS:
                    self.fx_level[i] = float(value)
                    if value > 0:
                        self.fx_saved[i] = float(value)
                else:
                    return False
            elif p[1] == "headamp":
                if address in m.aux_gain:
                    self.aux_trim = float(value)
                elif int(p[2]) <= m.n:
                    self.gain[int(p[2]) - 1] = float(value)
                else:
                    return False
            elif p[1] == "-stat" and p[2] == "solosw":
                if p[3] == m.aux_solo:
                    self.aux_solo = int(value) == 1
                elif p[3] == m.fx_solo:
                    self.fxr_solo = int(value) == 1
                elif int(p[3]) <= m.n:
                    self.solo[int(p[3]) - 1] = int(value) == 1
                else:
                    return False
            elif address in m.aux_gain:
                self.aux_trim = float(value)
            else:
                k = {"/lr/mix/fader": ("lr_fader", float), "/lr/mix/on": ("lr_mute", lambda v: int(v) == 0),
                     "/rtn/1/mix/fader": ("fxr_fader", float), "/rtn/1/mix/on": ("fx_rtn_on", lambda v: int(v) == 1),
                     "/rtn/aux/mix/fader": ("aux_fader", float), "/rtn/aux/mix/on": ("aux_mute", lambda v: int(v) == 0),
                     f"/rtn/aux/mix/{FX_BUS}/level": ("aux_fx", float)}.get(address)
                if not k:
                    return False
                setattr(self, k[0], k[1](value))
        except (IndexError, ValueError, TypeError):
            return False
        if self.ready:
            self.follow()
        return True

    def reload(self):
        """끊겼다가 다시 연결된 뒤: 상태를 새로 읽고 페이더 튐 방지를 다시 건다"""
        if self.bridges:
            self.bridges[0].sync()
            for b in self.bridges:
                b.arm_takeover()
                b.refresh_leds()


class Bridge:
    """컨트롤러 한 대. 자리(layout)마다 맡은 것이 다르다: bank(뱅크 채널) · aux · fx(리버브 리턴) · lr(메인)"""

    def __init__(self, osc, midi_out, profile=None, desk=None):
        self.desk = desk or Desk(osc)
        self.osc, self.out = osc, midi_out
        self.prof = profile or surface.PRESET["smc-mixer"]
        self.N = self.prof.strips
        self.bank = len(self.desk.bridges) if self.prof.banked else 0        # 두 번째 컨트롤러는 다음 뱅크부터
        self.phys = [None] * self.N           # 페이더의 실제 손 위치
        self.picked = [True] * self.N         # True = 페이더가 실제 값을 잡아서 따라가는 중
        self.kphys = [None] * self.N          # 끝이 있는 노브의 손 위치
        self.kpicked = [False] * self.N
        self.seen = [None] * self.N
        self.waiting = set()
        self.moved = [-9.0] * self.N
        self.fine = False                     # 정밀 모드 (페이더 움직임 1/4만 반영)
        self._fb_sent, self._fb_time = [None] * self.N, [0.0] * self.N
        self._lights = {}
        self.desk.bridges.append(self)
        self.fit_model()

    # ------------------------------------------------ 자리
    def fit_model(self):
        self.BANKS = self.m.banks_of(max(1, len(self.prof.banked)))
        self.bank = max(0, min(self.bank, len(self.BANKS) - 1))

    def set_model(self, m):
        self.desk.set_model(m)

    def place(self, strip):
        """이 자리가 맡은 것 → ("ch", 번호) · ("aux", None) · ("fx", None) · ("lr", None) · None(비어 있음)"""
        p = self.prof.layout[strip] if strip is not None and strip < self.N else "none"
        if p == "bank":
            c = self.ch(strip)
            return ("ch", c) if c else None
        return (p, None) if p == "lr" or p in ("aux", "fx") and self.m.has(p) else None

    def ch(self, strip):
        """자리 -> 채널 번호. 뱅크 채널 자리가 아니거나 해당 없으면 None."""
        if strip not in self.prof.banked:
            return None
        first, last = self.BANKS[self.bank]
        c = first + self.prof.banked.index(strip)
        return c if c <= last else None

    def strip_of(self, kind, c=None):
        """화면의 채널 → 이 컨트롤러의 자리 (없으면 None)"""
        for i in range(self.N):
            if self.place(i) == (kind, c):
                return i
        return None

    def strip_name(self, strip):
        k, c = self.place(strip) or ("", None)
        return {"ch": f"CH{c}", "aux": self.m.aux_name, "fx": self.m.fx_name, "lr": "Main LR"}.get(k, f"#{strip + 1}")

    # ------------------------------------------------ 상태 읽기
    def sync(self):
        """믹서의 현재 뮤트·솔로·게인 상태를 읽어 옴"""
        self.ready = False
        try:
            self._sync()
        finally:
            self.ready = True

    def _sync(self):
        osc, d = self.osc, self.desk
        if not hasattr(osc, "query"):
            return
        print(tr("믹서 현재 상태 읽는 중...", "Reading the current state of the mixer..."))
        if hasattr(osc, "probe"):
            if osc.probe():
                print(tr("실제 믹서 응답 확인 ✔", "Mixer is answering ✔") + f" ({osc.name})")
            elif osc.fake:
                print(tr("실제 믹서 응답 없음 → 가상 믹서만으로 동작합니다", "No answer from a real mixer → running with the virtual mixer only"))
            else:
                print(tr("⚠ 실제 믹서 응답 없음 — 랜선·Wi-Fi 연결을 확인하십시오. "
                      "(믹서 없이 시험하려면 '페이더 화면'을 켜십시오)", "⚠ No answer from the mixer — check the cable or Wi-Fi connection. "
                      "(To try the app without a mixer, turn on 'Fader view')"))
                return
            self.set_model(osc.model)
        m, got = d.m, 0
        for c in range(1, m.n + 1):
            v = osc.query(f"/ch/{c:02d}/mix/on")
            if v is not None:
                d.mute[c - 1] = int(v) == 0
                got += 1
            if m.has("solo"):
                v = osc.query(f"/-stat/solosw/{c:02d}")
                if v is not None:
                    d.solo[c - 1] = int(v) == 1
            if m.has("gain"):
                v = osc.query(f"/headamp/{c:02d}/gain")
                if v is not None:
                    d.gain[c - 1] = float(v)
            v = osc.query(f"/ch/{c:02d}/mix/fader")
            if v is not None:
                d.fader[c - 1] = float(v)
            v = osc.query(f"/ch/{c:02d}/mix/{FX_BUS}/level") if m.has("fx") else None
            if v is not None:
                d.fx_level[c - 1] = float(v)
                if float(v) > 0:
                    d.fx_saved[c - 1] = float(v)
        look = ["/lr/mix/on", "/lr/mix/fader"]
        if m.has("fx"):
            look += ["/rtn/1/mix/on", "/rtn/1/mix/fader"]
        if m.has("aux"):
            look += ["/rtn/aux/mix/on", "/rtn/aux/mix/fader", f"/rtn/aux/mix/{FX_BUS}/level"] + list(m.aux_gain[:1])
        if m.has("solo"):
            look += [f"/-stat/solosw/{n}" for n in (m.aux_solo, m.fx_solo) if n]
        for a in look:
            v = osc.query(a)
            if v is not None:
                d.apply(a, v)
        for attr, a in (("lr_bal", "/lr/mix/pan"), ("aux_bal", "/rtn/aux/mix/pan"), ("fxr_bal", "/rtn/1/mix/pan")):
            if m.kind in ("xair", "x32"):
                v = osc.query(a)
                if v is not None:
                    setattr(d, attr, float(v))
        if d.aux_fx:
            d.aux_fx_saved = d.aux_fx
        for b in d.bridges:
            b.arm_takeover()
        if got:
            print(tr(f"믹서 상태 동기화 완료 ({got}/{m.n} 채널)", f"Mixer state synced: complete ({got}/{m.n} channels)"))
            if not getattr(osc, "fx_ok", True):
                print(self.no_fx())
        elif m.kind == "qu":
            print(tr("⚠ Qu가 채널 상태를 보내지 않았습니다. 버튼을 한 번 누르면 그때부터 맞습니다", "⚠ The Qu did not send its channel state. Lights will be right after the first press"))
        else:
            print(tr("⚠ 믹서 응답 없음 — IP와 Wi-Fi 연결을 확인하십시오.", "⚠ No answer from the mixer — check the IP and the Wi-Fi connection."))

    def send(self, addr, value, quiet=False):
        self.osc.send_message(addr, value)
        line = f"  -> {self.osc.shown(addr) if hasattr(self.osc, 'shown') else addr} {value}"
        if quiet:
            self.last_line = line      # 화면 상태줄에만 표시 (기록칸 부담 줄임)
        else:
            print(line)

    # ------------------------------------------------ 페이더
    TAKE_TOL = 0.016   # SMC-Mixer 페이더 한 칸(약 128~256/16383) 이내면 "위치 맞음"
    FEEDBACK = True
    FB_MIN_GAP = 0.04  # 같은 페이더에 값을 돌려보내는 최소 간격(초) — 블루투스 부담 줄임
    UNITY = 0.75       # 페이더 0 dB 위치

    def target(self, strip):
        """이 자리가 조작하는 믹서 페이더의 실제 값 (모르면 None)"""
        k, c = self.place(strip) or (None, None)
        d = self.desk
        return {"ch": lambda: d.fader[c - 1], "aux": lambda: d.aux_fader, "fx": lambda: d.fxr_fader, "lr": lambda: d.lr_fader}.get(k, lambda: None)()

    def set_target(self, strip, val):
        """이 자리가 조작하는 믹서 페이더 값을 기억하고 믹서로 보냄"""
        k, c = self.place(strip) or (None, None)
        if k is None:
            return False
        d = self.desk
        if k == "ch":
            d.fader[c - 1], a = val, f"/ch/{c:02d}/mix/fader"
        else:
            attr, a = {"aux": ("aux_fader", "/rtn/aux/mix/fader"), "fx": ("fxr_fader", "/rtn/1/mix/fader"), "lr": ("lr_fader", "/lr/mix/fader")}[k]
            setattr(d, attr, val)
        self.seen[strip] = val
        self.send(a, val, quiet=True)
        return True

    def free(self):
        """튐 방지가 필요 없는 컨트롤러 (모터 페이더이거나, 끈 경우)"""
        return self.prof.motor or not self.prof.pickup

    def arm_takeover(self, strips=None):
        """페이더 위치가 실제 값과 다르면, 실제 값 위치를 지날 때까지 반영하지 않음"""
        strips = range(self.N) if strips is None else strips
        for st in strips:
            t, p = self.target(st), self.phys[st]
            self.seen[st] = t
            self.picked[st] = self.free() or t is None or (p is not None and abs(p - t) <= self.TAKE_TOL)
            self.kpicked[st] = False
        self.waiting.clear()
        self.send_fader_feedback(strips)

    def follow(self):
        """다른 데서(믹서·다른 컨트롤러) 값이 바뀐 뒤: 페이더 튐 방지와 불을 다시 맞춤"""
        for st in range(self.N):
            t = self.target(st)
            if t != self.seen[st]:
                p, self.seen[st] = self.phys[st], t
                self.picked[st] = self.free() or t is None or (p is not None and abs(p - t) <= self.TAKE_TOL)
                self.waiting.discard(st)
        self.refresh_leds(changed=True)

    def send_fader_feedback(self, strips=None, force=True):
        """실제 볼륨 위치를 돌려줌 → 모터 페이더는 움직이고, SMC-Mixer는 어긋난 채널의 노브 아래 불이 깜박임"""
        if not self.out or not self.FEEDBACK or not self.prof.fader_out:
            return
        now = time.monotonic()
        for st in range(self.N) if strips is None else strips:
            t = self.target(st)
            if t is None:
                continue
            key = round(t * 16383)
            if not force and key == self._fb_sent[st]:
                continue
            if not force and now - self._fb_time[st] < self.FB_MIN_GAP:
                continue                      # 너무 잦으면 건너뜀 — sync_fader_leds가 곧 마지막 값을 보냄
            if self.prof.motor and now - self.moved[st] < 0.35:
                continue                      # 손으로 움직이는 동안 모터가 맞서지 않게
            try:
                for m in self.prof.fader_msgs(st, t):
                    self.out.send(m)
                self._fb_sent[st], self._fb_time[st] = key, now
            except Exception:
                pass

    def sync_fader_leds(self):
        """실제 볼륨이 바뀐 자리만 컨트롤러에 다시 알려 줌 (App이 0.1초마다 호출)"""
        self.send_fader_feedback(force=False)

    def on_fader(self, strip, val):
        """튐 방지를 거쳐 페이더 값 반영"""
        prev, self.phys[strip] = self.phys[strip], val
        self.moved[strip] = time.monotonic()
        if not self.ready:
            self.last_line = tr("  믹서 상태를 읽는 중 — 잠시 뒤부터 따라갑니다", "  Reading the mixer — the faders will follow in a moment")
            return
        t = self.target(strip)
        name = self.strip_name(strip)
        if not self.picked[strip] and t is not None:
            crossed = prev is not None and (prev - t) * (val - t) <= 0
            if abs(val - t) <= self.TAKE_TOL or crossed:
                self.picked[strip] = True
                self.waiting.discard(strip)
                self.last_line = tr(f"  {name} 연결됨", f"  {name} connected")
                print(tr(f"✔ {name} 페이더 위치 맞음 — 이제 따라갑니다", f"✔ {name} fader matched — it now follows your hand"))
                return      # 연결되는 순간엔 실제 값을 그대로 유지 (튐 없음), 다음 움직임부터 따라감
            way = tr("올려", "up") if val < t else tr("내려", "down")
            self.last_line = tr(f"  {name}: 페이더를 {way} 실제 위치({fader_db(t)} dB)에 맞추십시오", f"  {name}: move the fader {way} to the actual level ({fader_db(t)} dB)")
            if strip not in self.waiting:
                self.waiting.add(strip)
                print(tr(f"⏸ {name} 튐 방지 대기 — 페이더를 {way} 실제 위치에 맞추면 따라갑니다", f"⏸ {name} on hold to prevent a jump — move the fader {way} to the actual level to pick it up"))
            return
        if self.fine and prev is not None and t is not None:
            # 정밀 모드: 움직인 거리의 1/4만 반영 (상대 조정)
            val = round(min(1.0, max(0.0, t + (val - prev) * FINE_RATIO)), 4)
        self.set_target(strip, val)
        if self.fine:
            self.last_line = tr(f"  [정밀] {name} {fader_db(val)} dB", f"  [Fine] {name} {fader_db(val)} dB")
        self.send_fader_feedback([strip], force=False)   # DAW처럼 "반영됨"을 돌려보냄 (LED 일치 표시)

    def toggle_fine(self):
        self.fine = not self.fine
        if self.fine:
            print(tr(f"🎚 정밀 모드 켜짐 — 페이더 움직임의 1/{int(1 / FINE_RATIO)}만 반영합니다", f"🎚 Fine mode turned on — faders move at 1/{int(1 / FINE_RATIO)} of the distance"))
        else:
            # 정밀 모드 동안 물리 위치와 실제 값이 벌어졌으므로 튐 방지를 다시 걸어 줌
            self.arm_takeover()
            print(tr("🎚 정밀 모드 꺼짐 — 위치가 다른 페이더는 튐 방지 후 다시 연결됩니다", "🎚 Fine mode off — faders that no longer match will wait until you meet the actual level"))

    def let_go(self, strip, val):
        """페이더가 아닌 것으로 볼륨을 바꾼 뒤: 페이더가 다시 만나야 따라가게"""
        p = self.phys[strip]
        self.picked[strip] = self.free() or p is not None and abs(p - val) <= self.TAKE_TOL
        self.waiting.discard(strip)
        self.send_fader_feedback([strip])

    def reset_fader(self, strip):
        """네모 버튼: 물리 페이더 위치와 상관없이 그 채널 볼륨을 0 dB로 바로 설정"""
        if not self.set_target(strip, self.UNITY):
            return
        name = self.strip_name(strip)
        print(tr(f"↺ {name} 볼륨 0 dB로 설정 — 물리 페이더와 분리됨 (0 dB 위치까지 움직이면 다시 따라감)", f"↺ {name} level set to 0 dB — released from the physical fader (move it through 0 dB to pick it up again)"))
        self.let_go(strip, self.UNITY)

    # ------------------------------------------------ 뱅크
    def set_bank(self, b):
        self.bank = max(0, min(len(self.BANKS) - 1, b))
        first, last = self.BANKS[self.bank]
        chs = f"CH{first}~{last}" if first != last else f"CH{first}"
        k = len(self.prof.banked)
        fixed = [(i, p) for i, p in enumerate(self.prof.layout) if p in ("aux", "fx", "lr") and self.place(i)]
        ko, en = f"[뱅크 {self.bank + 1}] 1~{k}번 = {chs}", f"[Bank {self.bank + 1}] 1-{k} = {chs}"
        for i, p in fixed:
            n = {"aux": self.m.aux_name, "fx": self.m.fx_name, "lr": "Main LR"}[p]
            ko, en = ko + f" · {i + 1}번 = {n}", en + f" · {i + 1} = {n}"
        print(tr(ko, en))
        self.arm_takeover(self.prof.banked)
        self.refresh_leds()

    # ------------------------------------------------ 불
    def light(self, job, on):
        """버튼 불"""
        m = self.prof.light(job, on)
        self._lights[job] = bool(on)
        if m is not None and self.out:
            try:
                self.out.send(m)
            except Exception:
                pass

    def led(self, note, on):
        """큐 버튼의 불 (매키 번호 91~95로 부른다)"""
        self.light(CUE_JOBS[note], on)

    def refresh_leds(self, changed=False):
        """changed=True면 바뀐 불만"""
        if not self.out:
            return
        d, want = self.desk, {}
        for s in range(self.N):
            k, c = self.place(s) or (None, None)
            i = c - 1 if c else 0
            want[f"mute.{s}"] = {"ch": d.mute[i], "aux": d.aux_mute, "fx": not d.fx_rtn_on, "lr": d.lr_mute}.get(k, False)
            want[f"solo.{s}"] = {"ch": d.solo[i], "aux": d.aux_solo, "fx": d.fxr_solo}.get(k, False)
            # 리버브 버튼: 보내기가 켜진 채널 / 메인 자리는 리버브 전체
            want[f"fx.{s}"] = {"ch": d.fx_level[i], "aux": d.aux_fx, "lr": d.fx_rtn_on and self.m.has("fx")}.get(k, False)
            want[f"zero.{s}"] = self.prof.layout[s] != "bank"          # 네모: 채널은 누를 때만, 고정 자리는 늘 켬
        want["pause"] = bool(self.qlab and self.qlab.led_on)
        want["stop_all"] = bool(self.qlab and getattr(self.qlab, "stop_led_on", False))
        for job, on in want.items():
            if not changed or self._lights.get(job) != bool(on):
                self.light(job, on)

    # ------------------------------------------------ 리버브
    def no_fx(self):
        if self.m.kind == "wing":
            return Both("[안내] 이 WING에는 FX1을 끼운 버스가 없어 리버브 버튼은 쓰지 않습니다 (리버브로 쓸 버스의 인서트에 FX1을 넣으면 됩니다)",
                        "[Info] No bus on this WING has FX1 inserted, so the reverb buttons are not used (insert FX1 on the bus you use for reverb)")
        return Both("[안내] 이 X32의 FX1은 버스로 연결돼 있지 않아 R 버튼(리버브 보내기)은 쓰지 않습니다 (X32의 FX1 입력을 MIX 13 같은 버스로 고르면 됩니다)",
                    "[Info] FX1 on this X32 is not fed by a mix bus, so the R buttons (reverb send) are not used (choose a bus such as MIX 13 as the FX1 input)")

    def wake_fx(self):
        """리버브 전체가 꺼진 상태에서 보내기를 켜면, 소리가 나도록 전체(리턴)도 함께 켬"""
        if not self.desk.fx_rtn_on:
            self.desk.fx_rtn_on, self.desk.fx_snapshot = True, []
            self.send("/rtn/1/mix/on", 1)
            print(tr("FX1(리버브) 전체도 함께 켰습니다", "The FX1 (reverb) return was switched on too"))

    def toggle_fx(self, n):
        """리버브 버튼: 채널의 보내기 켜기/끄기, 메인 자리 = 리버브 전체 켜기/끄기"""
        k, c = self.place(n) or (None, None)
        d, osc = self.desk, self.osc
        if k is None:
            return
        if not self.m.has("fx"):
            self.missing("fx")
            return
        if k in ("ch", "aux") and not getattr(osc, "fx_ok", True):
            self.last_line = "  " + str(self.no_fx())
            print(self.no_fx())
            self.refresh_leds()
            return
        if k == "lr":
            d.fx_rtn_on = not d.fx_rtn_on
            if not d.fx_rtn_on:
                # 전체 끄기: 켜져 있던 채널을 기억하고 모두 끔
                d.fx_snapshot = [x for x in range(1, self.m.n + 1) if d.fx_level[x - 1] and d.fx_level[x - 1] > 0]
                for x in d.fx_snapshot:
                    d.fx_saved[x - 1], d.fx_level[x - 1] = d.fx_level[x - 1], 0.0
                    osc.send_message(f"/ch/{x:02d}/mix/{FX_BUS}/level", 0.0)
                self.send("/rtn/1/mix/on", 0)
                names = ", ".join(f"CH{x}" for x in d.fx_snapshot) or tr("없음", "none")
                print(tr(f"FX1(리버브) 전체 꺼짐 — 꺼진 채널: {names}", f"FX1 (reverb) off for everything — channels switched off: {names}"))
            else:
                # 전체 켜기: 기억해 둔 채널만 원래 양으로 다시 켬
                self.send("/rtn/1/mix/on", 1)
                for x in d.fx_snapshot:
                    lv = d.fx_saved[x - 1] or FX_DEFAULT
                    d.fx_level[x - 1] = lv
                    osc.send_message(f"/ch/{x:02d}/mix/{FX_BUS}/level", round(lv, 4))
                names = ", ".join(f"CH{x}" for x in d.fx_snapshot) or tr("없음", "none")
                print(tr(f"FX1(리버브) 전체 켜짐 — 다시 켠 채널: {names}", f"FX1 (reverb) back on — channels switched on again: {names}"))
                d.fx_snapshot = []
            self.refresh_leds()
            return
        if k == "fx":
            print(tr(f"{n + 1}번(FX1 리턴)의 리버브 버튼은 기능이 없습니다 — 리버브 전체는 메인 자리의 리버브 버튼, FX1 뮤트는 {n + 1}번 뮤트",
                     f"The reverb button on strip {n + 1} (FX1 return) does nothing — use the one on the Main strip for all reverb, mute on strip {n + 1} to mute FX1"))
            self.refresh_leds()
            return
        a = f"/ch/{c:02d}/mix/{FX_BUS}/level" if k == "ch" else f"/rtn/aux/mix/{FX_BUS}/level"
        lv = d.fx_level[c - 1] if k == "ch" else d.aux_fx
        if lv is None and hasattr(osc, "query"):
            v = osc.query(a)
            lv = float(v) if v is not None else 0.0
        if lv and lv > 0:
            new = 0.0
            if k == "ch":
                d.fx_saved[c - 1] = lv
            else:
                d.aux_fx_saved = lv
        else:
            new = (d.fx_saved[c - 1] if k == "ch" else d.aux_fx_saved) or FX_DEFAULT
        if k == "ch":
            d.fx_level[c - 1] = new
        else:
            d.aux_fx = new
        self.send(a, round(new, 4))
        if new > 0:
            self.wake_fx()
        name = f"CH{c}" if k == "ch" else self.m.aux_name
        print(tr(f"{name} FX1(리버브) 보내기 {'켜짐' if new > 0 else '꺼짐'}", f"{name} FX1 (reverb) send {'turned on' if new > 0 else 'off'}"))
        self.refresh_leds()

    def missing(self, cap):
        """이 믹서에 없는 기능의 버튼·노브를 만졌을 때"""
        w = {"gain": ("게인", "gain"), "solo": ("솔로", "solo"), "fx": ("리버브 보내기", "reverb send")}[cap]
        self.last_line = tr(f"  {self.m.name}은(는) {w[0]}을(를) 랜으로 조절할 수 없습니다", f"  {self.m.name} has no network control for {w[1]}")
        self.refresh_leds(changed=True)

    # ------------------------------------------------ 노브
    def knob(self, s, step):
        """돌아가는 노브: 한 칸 0.5 dB"""
        k, c = self.place(s) or (None, None)
        d, osc, m = self.desk, self.osc, self.m
        if k is None:
            return
        if k == "aux" and m.aux_gain:
            # AUX: XR18·MR18은 아날로그 입력 17·18의 게인, X32는 AUX IN 1·2의 트림
            if d.aux_trim is None and hasattr(osc, "query"):
                v = osc.query(m.aux_gain[0])
                if v is not None:
                    d.aux_trim = float(v)
            if d.aux_trim is None:
                print(tr("AUX(MR) 현재 게인을 읽지 못해 건너뜁니다 (믹서 연결 확인)", "Skipped: could not read the current AUX gain (check the mixer connection)"))
                return
            g = round(min(1.0, max(0.0, d.aux_trim + step * (TRIM_STEP if m.aux_trim else m.gain_step()))), 4)
            d.aux_trim = g
            for a in m.aux_gain:             # 스테레오 오른쪽도 같이
                osc.send_message(a, g)
            db = g * 36 - 18 if m.aux_trim else m.gain_db(g)
            self.last_line = tr(f"  -> AUX(MR) 게인 {db:+.1f} dB", f"  -> AUX gain {db:+.1f} dB")
        elif k != "ch":
            # 리버브 리턴 · Main LR: 입력 게인이 없어 볼륨(페이더)을 한 칸 0.5 dB씩 조절
            cur = self.target(s)
            cur = 0.75 if cur is None else cur
            db = -90.0 if cur <= 0 else (cur * 40 - 30 if cur >= 0.5 else cur * 80 - 50 if cur >= 0.25
                                           else cur * 160 - 70 if cur >= 0.0625 else cur * 480 - 90)
            val = round(db_to_v(max(-90.0, min(10.0, db + step * 0.5))), 4)
            self.set_target(s, val)
            self.let_go(s, val)
            self.last_line = f"  -> {self.strip_name(s)} {fader_db(val)} dB"
        elif not m.has("gain"):
            self.missing("gain")
        elif self.read_gain(c):
            self.set_gain(c, self.gain[c - 1] + step * self.gain_step(c))

    def gain_step(self, c):
        return TRIM_STEP if c in getattr(self.osc, "trim_ch", ()) else self.m.gain_step()

    def read_gain(self, c):
        """지금 게인을 알고 있으면(또는 읽었으면) True"""
        osc = self.osc
        ha = getattr(osc, "real", None) if getattr(osc, "real_ok", None) else None
        if hasattr(ha, "check_ha") and ha.check_ha(c):
            self.gain[c - 1] = None           # 믹서에서 입력 연결이 바뀜 → 새 프리앰프의 값부터 다시 읽음
        if self.gain[c - 1] is None and hasattr(osc, "query"):
            v = osc.query(f"/headamp/{c:02d}/gain")
            if v is not None:
                self.gain[c - 1] = float(v)
        if self.gain[c - 1] is None:
            print(tr(f"CH{c} 현재 게인을 읽지 못해 건너뜁니다 (믹서 연결 확인)", f"Skipped: could not read the current CH{c} gain (check the mixer connection)"))
            return False
        return True

    def set_gain(self, c, g):
        osc = self.osc
        ha = getattr(osc, "real", None) if getattr(osc, "real_ok", None) else None
        g = round(min(1.0, max(0.0, g)), 4)
        self.gain[c - 1] = g
        osc.send_message(f"/headamp/{c:02d}/gain", g)
        amps = getattr(ha, "ha", {})
        h = amps.get(c)
        for c2 in [x for x, v in amps.items() if h is not None and v == h and x != c]:
            self.gain[c2 - 1] = g             # X32에서 같은 프리앰프를 쓰는 다른 채널
            osc.told(f"/headamp/{c2:02d}/gain", g)
            osc.mirror(f"/headamp/{c2:02d}/gain", g)
        trim = c in getattr(osc, "trim_ch", ())
        db = g * 36 - 18 if trim else self.m.gain_db(g)
        word = tr("트림", "trim") if trim else tr("게인", "gain")
        self.last_line = f"  -> CH{c} {word} {db:+.1f} dB"

    def knob_abs(self, s, v):
        """끝이 있는 노브: 게인이 갑자기 뛰지 않게, 지금 게인 자리를 지난 뒤부터 따라간다"""
        k, c = self.place(s) or (None, None)
        prev, self.kphys[s] = self.kphys[s], v
        if k is None or not self.ready:
            return
        if k != "ch":
            self.last_line = tr(f"  {self.strip_name(s)}: 이 노브는 채널 게인에만 씁니다", f"  {self.strip_name(s)}: this knob is for channel gain only")
            return
        if not self.m.has("gain"):
            self.missing("gain")
            return
        if not self.read_gain(c):
            return
        t = self.gain[c - 1]
        if self.kpicked[s] and abs(prev - t) > 0.03:       # 그사이 다른 데서 바뀜
            self.kpicked[s] = False
        if not self.kpicked[s]:
            if abs(v - t) <= 0.012 or prev is not None and (prev - t) * (v - t) <= 0:
                self.kpicked[s] = True
            else:
                way = tr("오른쪽", "right") if v < t else tr("왼쪽", "left")
                self.last_line = tr(f"  CH{c} 게인: 노브를 {way}으로 돌려 지금 값에 맞추십시오", f"  CH{c} gain: turn the knob {way} until it meets the current value")
                return
        self.set_gain(c, v)

    # ------------------------------------------------ 들어온 신호
    def handle(self, msg):
        ev = self.prof.decode(msg)
        if ev is None:
            if msg.type == "note_on" and msg.velocity > 0:
                print(tr(f"[버튼 확인] 방금 누른 키의 번호: {msg.note} (아직 기능 없음)", f"[Button check] Number of the key you just pressed: {msg.note} (no function yet)"))
            return
        job, s, v = ev
        # 믹서 조작(페이더·노브·채널 버튼) → 믹서 화면을 앞으로, 뱅크 버튼 → 이 프로그램을 앞으로 (어떤 뱅크인지 보이도록)
        if s is not None and v is not False:
            self.desk.front("mixer")
        elif job in ("bank_prev", "bank_next") and v:
            self.desk.front("app")
        if s is not None and s >= self.N:
            return
        if job == "fader":
            self.on_fader(s, v)
        elif job == "knob":
            (self.knob_abs if self.prof.knob == "abs" else self.knob)(s, v)
        elif not v:
            self.release(job, s)
        else:
            self.press(job, s)
        self.desk.follow(but=self)

    def release(self, job, s):
        if job == "zero":
            self.light(f"zero.{s}", self.prof.layout[s] != "bank")   # 채널은 불 끄기, 고정 자리는 늘 켜 둠
        elif job == "pause":
            self.light(job, bool(self.qlab and self.qlab.led_on))    # 일시정지 중이면 불 유지
        elif job == "stop_all":
            self.light(job, bool(self.qlab and getattr(self.qlab, "stop_led_on", False)))
        elif job in CUE_NOTES:
            self.light(job, False)                                   # 큐 버튼: 누르는 동안만 불
        elif s is not None:
            self.light(f"{job}.{s}", self._lights.get(f"{job}.{s}"))  # 버튼이 스스로 불을 끄는 기종도 상태에 맞게

    def press(self, job, s):
        d = self.desk
        k, c = self.place(s) or (None, None)
        if job == "mute":
            if k == "ch":
                d.mute[c - 1] = not d.mute[c - 1]
                self.send(f"/ch/{c:02d}/mix/on", 0 if d.mute[c - 1] else 1)
            elif k == "lr":
                d.lr_mute = not d.lr_mute
                self.send("/lr/mix/on", 0 if d.lr_mute else 1)
            elif k == "fx":
                d.fx_rtn_on = not d.fx_rtn_on                        # 리버브 리턴 뮤트 (= 리버브 전체 소리)
                self.send("/rtn/1/mix/on", 1 if d.fx_rtn_on else 0)
            elif k == "aux":
                d.aux_mute = not d.aux_mute
                self.send("/rtn/aux/mix/on", 0 if d.aux_mute else 1)
            self.refresh_leds()
        elif job == "solo":
            if k == "lr":
                print(tr("Main LR은 솔로 기능이 없습니다", "Main LR has no solo"))
            elif k and not self.m.has("solo"):
                self.missing("solo")
            elif k == "ch":
                d.solo[c - 1] = not d.solo[c - 1]
                self.send(f"/-stat/solosw/{c:02d}", 1 if d.solo[c - 1] else 0)
            elif k:
                attr, n = ("aux_solo", self.m.aux_solo) if k == "aux" else ("fxr_solo", self.m.fx_solo)
                setattr(d, attr, not getattr(d, attr))
                self.send(f"/-stat/solosw/{n}", 1 if getattr(d, attr) else 0)
            self.refresh_leds()
        elif job == "fx":
            self.toggle_fx(s)
        elif job == "zero":
            if k == "lr":
                self.refresh_leds()                                  # 메인 자리의 네모: 기능 없음
            else:
                self.light(f"zero.{s}", True)                        # 누르는 동안만 불 켜짐
                self.reset_fader(s)
        elif job in ("bank_prev", "bank_next"):
            self.set_bank(self.bank + (1 if job == "bank_next" else -1))
        elif job in CUE_NOTES:
            self.qlab_button(CUE_NOTES[job])
        elif job in ("vol_up", "vol_down"):
            self.sys_volume(1 if job == "vol_up" else -1)
        elif job in ("left", "right"):
            if d.slides:
                self.arrow_key(job == "right")
            else:
                self.last_line = tr("  프리젠테이션 연동이 꺼져 있습니다", "  Presentation link is off")
                print(tr("[버튼 확인] ◀ ▶ 버튼: 프리젠테이션 연동이 꺼져 있습니다 (왼쪽 '프리젠테이션'의 토글 켜기)",
                         "[Button check] ◀ ▶ buttons: the presentation link is off (turn on the toggle in 'Presentation' on the left)"))

    # 운영체제마다 다른 것 (앱에서 채움)
    def arrow_key(self, right):
        pass

    def sys_volume(self, direction):
        pass

    def qlab_button(self, n):
        pass


def _shared(name):
    return property(lambda self: getattr(self.desk, name), lambda self, v: setattr(self.desk, name, v))


for _n in ("m", "mute", "solo", "gain", "fader", "fx_level", "fx_saved", "lr_mute", "lr_bal", "lr_fader", "fx_rtn_on", "fx_snapshot", "aux_fader", "aux_mute",
           "aux_bal", "aux_trim", "aux_solo", "aux_fx", "aux_fx_saved", "fxr_fader", "fxr_bal", "fxr_solo", "fxr_trim", "ready", "qlab", "want_front",
           "front_seq", "last_line", "vol_show", "on_model"):
    setattr(Bridge, _n, _shared(_n))          # 믹서 상태는 컨트롤러끼리 함께 쓴다

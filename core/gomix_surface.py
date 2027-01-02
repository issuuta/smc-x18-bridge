# -*- coding: utf-8 -*-
"""GoMix 컨트롤러 등록 (윈도우용·맥용이 함께 쓴다)

컨트롤러마다 다른 미디 신호를 앱이 아는 '일'로 바꾸고(decode), 불과 모터 페이더는 거꾸로 바꿔 보낸다(encode).
  신호 이름: "cc:채널:번호" · "note:채널:번호" · "pb:채널:0" (채널은 0부터)
  일 이름:   "fader.0" "knob.0" "mute.0" "solo.0" "fx.0" "zero.0" (끝 숫자 = 왼쪽부터 0) · "bank_prev" "go" …"""
import json
import os
import re

import mido


def tr(ko, en):          # 앱이 켜질 때 앱의 tr로 바뀐다
    return ko


ROWS = ("fader", "mute", "solo", "fx", "knob", "zero")          # 페이더마다 하나씩 있는 것
ROW_NAMES = {"fader": ("페이더", "Fader"), "mute": ("뮤트", "Mute"), "solo": ("솔로", "Solo"), "fx": ("리버브", "Reverb"),
             "knob": ("노브", "Knob"), "zero": ("0 dB", "0 dB")}
SINGLES = ("bank_prev", "bank_next", "go", "pause", "stop_all", "cue_prev", "cue_next", "left", "right", "vol_up", "vol_down")
SINGLE_NAMES = {"bank_prev": ("이전 뱅크", "Previous bank"), "bank_next": ("다음 뱅크", "Next bank"), "go": ("GO (재생)", "GO (play)"),
                "pause": ("일시정지", "Pause"), "stop_all": ("전체 정지", "Stop all"), "cue_prev": ("이전 큐", "Previous cue"),
                "cue_next": ("다음 큐", "Next cue"), "left": ("◀ 이전 슬라이드", "◀ Previous slide"), "right": ("▶ 다음 슬라이드", "▶ Next slide"),
                "vol_up": ("컴퓨터 볼륨 ▲", "Computer volume ▲"), "vol_down": ("컴퓨터 볼륨 ▼", "Computer volume ▼")}
PLACES = {"bank": ("뱅크 채널", "Bank channel"), "aux": ("AUX", "AUX"), "fx": ("FX1 리턴", "FX1 return"), "lr": ("메인", "Main"), "none": ("쓰지 않음", "Not used")}


def src_of(msg):
    """미디 신호 → (신호 이름, 값 0~127 또는 0~1) — 아는 종류가 아니면 (None, 0)"""
    if msg.type == "control_change":
        return f"cc:{msg.channel}:{msg.control}", msg.value
    if msg.type in ("note_on", "note_off"):
        return f"note:{msg.channel}:{msg.note}", msg.velocity if msg.type == "note_on" else 0
    if msg.type == "pitchwheel":
        return f"pb:{msg.channel}:0", (msg.pitch + 8192) / 16383 * 127
    return None, 0


def src_label(src):
    """사람이 읽는 신호 이름"""
    if not src:
        return ""
    t, ch, n = src.split(":")
    return {"cc": f"CC {n}", "note": tr(f"노트 {n}", f"Note {n}"), "pb": f"PB {int(ch) + 1}"}[t]


def msg_to(src, value):
    """신호 이름과 값(0~127) → 보낼 미디 신호"""
    t, ch, n = src.split(":")
    if t == "cc":
        return mido.Message("control_change", channel=int(ch), control=int(n), value=int(round(value)))
    if t == "note":
        return mido.Message("note_on", channel=int(ch), note=int(n), velocity=int(round(value)))
    return mido.Message("pitchwheel", channel=int(ch), pitch=max(-8192, min(8191, int(round(value / 127 * 16383)) - 8192)))


def knob_step(v, flip=1):
    """돌아가는 노브(엔코더)의 상대값 → 칸 수. 1~ = 오른쪽, 65~ 또는 127~ = 왼쪽. flip=-1이면 반대로 보내는 기종"""
    if flip < 0 and 48 < v < 64:           # 64를 가운데로 쓰는 기종의 왼쪽
        return -(64 - v)
    d = v if v < 64 else v - 128 if v >= 112 else -(v - 64)
    return d * flip


class Profile:
    """컨트롤러 하나의 설정"""

    def __init__(self, d):
        self.id = d.get("id") or "custom"
        self.name = d.get("name") or "MIDI"
        self.match = [m.lower() for m in d.get("match", ())]       # 포트 이름에 이 말이 있으면 이 컨트롤러
        self.map = dict(d.get("map", {}))                          # 일 → 신호
        self.led = dict(d.get("led", {}))                          # 일 → 불을 켤 신호 (없으면 누르는 신호와 같음)
        self.led_on = int(d.get("led_on", 127))
        self.strips = int(d.get("strips") or 1 + max([int(k.split(".")[1]) for k in self.map if k.startswith("fader.")] or [-1]))
        self.layout = list(d.get("layout") or default_layout(self.strips))[:self.strips]
        self.layout += ["none"] * (self.strips - len(self.layout))
        self.knob = d.get("knob", "rel")                           # rel(돌아가는 노브) · abs(끝이 있는 노브)
        self.knob_flip = int(d.get("knob_flip", 1))
        self.toggle = bool(d.get("toggle", False))                 # 한 번 누르면 켜짐, 또 누르면 꺼짐을 보내는 버튼
        self.pickup = bool(d.get("pickup", True))                  # 페이더 튐 방지
        self.lights = bool(d.get("lights", True))                  # 버튼 불 돌려주기
        self.motor = bool(d.get("motor", False))                   # 모터 페이더
        self.fader_out = bool(d.get("fader_out", self.motor))      # 페이더 값을 돌려보냄 (모터가 없어도 불로 알려 주는 기종)
        self.extra = dict(d.get("extra", {}))                      # 같은 일을 하는 또 다른 신호
        self.preset = bool(d.get("preset", False))
        self.note = d.get("note")
        self.reindex()

    def reindex(self):
        self.back = {s: j for j, s in self.map.items()}
        self.back.update({s: j for s, j in self.extra.items() if s not in self.back})

    def to_dict(self):
        return {"id": self.id, "name": self.name, "match": self.match, "map": self.map, "led": self.led, "led_on": self.led_on,
                "strips": self.strips, "layout": self.layout, "knob": self.knob, "knob_flip": self.knob_flip, "toggle": self.toggle,
                "pickup": self.pickup, "lights": self.lights, "motor": self.motor, "fader_out": self.fader_out, "extra": self.extra}

    def copy(self, **kw):
        d = self.to_dict()
        d.update(kw)
        return Profile(d)

    @property
    def banked(self):
        """뱅크 채널을 맡는 페이더 자리들"""
        return [i for i, p in enumerate(self.layout) if p == "bank"]

    def fits(self, port):
        p = port.lower()
        return any(m and m in p for m in self.match)

    def count(self, row):
        return sum(1 for k in self.map if k.startswith(row + "."))

    def summary(self):
        a = [tr(f"페이더 {self.strips}", f"{self.strips} fader{'s' * (self.strips != 1)}")]
        if self.count("knob"):
            a.append(tr(f"노브 {self.count('knob')}", f"{self.count('knob')} knob" + "s" * (self.count("knob") != 1)))
        if self.motor:
            a.append(tr("모터", "motorized"))
        return " · ".join(a)

    # --- 들어온 신호 → 일
    def decode(self, msg):
        """→ (일, 자리, 값) 또는 None.  페이더·끝이 있는 노브 값 = 0~1, 돌아가는 노브 = 칸 수, 버튼 = True(누름)·False(뗌)"""
        src, v = src_of(msg)
        job = self.back.get(src)
        if job is None:
            return None
        row, _, i = job.partition(".")
        i = int(i) if i else None
        if row == "fader":
            return row, i, round(v / 127, 4)
        if row == "knob":
            return (row, i, round(v / 127, 4)) if self.knob == "abs" else (row, i, knob_step(v, self.knob_flip))
        if self.toggle:
            return row, i, True
        return row, i, v > 0

    # --- 일 → 돌려보낼 신호
    def light(self, job, on):
        s = self.led.get(job, self.map.get(job))
        if not self.lights or not s or s.startswith("pb"):
            return None
        return msg_to(s, self.led_on if on else 0)

    def fader_msgs(self, i, v):
        if not self.fader_out:
            return []
        s = [self.map.get(f"fader.{i}")] + [k for k, j in self.extra.items() if j == f"fader.{i}"]
        return [msg_to(x, v * 127) for x in s if x]


def default_layout(n):
    """페이더 수에 맞춘 처음 자리: 끝 셋은 AUX · 리버브 · 메인"""
    if n >= 6:
        return ["bank"] * (n - 3) + ["aux", "fx", "lr"]
    if n >= 2:
        return ["bank"] * (n - 1) + ["lr"]
    return ["bank"] * n


def mackie_map():
    m = {}
    for i in range(8):
        m.update({f"fader.{i}": f"pb:{i}:0", f"knob.{i}": f"cc:0:{16 + i}", f"fx.{i}": f"note:0:{i}", f"solo.{i}": f"note:0:{8 + i}",
                  f"mute.{i}": f"note:0:{16 + i}", f"zero.{i}": f"note:0:{24 + i}"})
    m.update({"bank_prev": "note:0:46", "bank_next": "note:0:47", "cue_prev": "note:0:91", "cue_next": "note:0:92", "pause": "note:0:93",
              "go": "note:0:94", "stop_all": "note:0:95", "vol_up": "note:0:96", "vol_down": "note:0:97", "left": "note:0:98", "right": "note:0:99"})
    return m


MACKIE_EXTRA = {"pb:8:0": "fader.7", "note:0:48": "bank_prev", "note:0:49": "bank_next"}
_row = lambda job, t, ch, first, n=8: {f"{job}.{i}": f"{t}:{ch}:{first + i}" for i in range(n)}

# 미리 만든 설정. 번호는 제조사 설명서나 공개된 정리에서 옮겼고, 실제 기기로는 아직 확인하지 못했다(SMC-Mixer만 실제로 재어 봄).
PRESETS = [Profile(d) for d in (
    dict(id="smc-mixer", name="SMC-Mixer", match=["smc"], map=mackie_map(), extra=MACKIE_EXTRA, knob="rel", fader_out=True, preset=True),
    dict(id="mackie", name="Mackie Control", match=["x-touch", "mackie", "mcu", "platform m", "faderport 8", "faderport 16"], map=mackie_map(),
         extra=MACKIE_EXTRA, knob="rel", motor=True, preset=True,
         note=("컨트롤러를 매키(MC) 모드로 켜십시오", "Turn the controller on in Mackie (MC) mode")),
    dict(id="nanokontrol2", name="nanoKONTROL2", match=["nanokontrol2"], knob="abs", preset=True,
         map={**_row("fader", "cc", 0, 0), **_row("knob", "cc", 0, 16), **_row("solo", "cc", 0, 32), **_row("mute", "cc", 0, 48), **_row("fx", "cc", 0, 64),
              "go": "cc:0:41", "pause": "cc:0:42", "stop_all": "cc:0:45", "cue_prev": "cc:0:43", "cue_next": "cc:0:44", "bank_prev": "cc:0:58",
              "bank_next": "cc:0:59", "left": "cc:0:61", "right": "cc:0:62"},
         note=("불을 켜려면 KORG 편집기에서 LED Mode를 External로 바꾸십시오", "For the lights, set LED Mode to External in the KORG editor")),
    dict(id="xtouch-compact", name="X-Touch Compact", match=["x-touch compact"], knob="abs", motor=True, led_on=1, preset=True,
         map={**_row("fader", "cc", 0, 1, 9), **_row("knob", "cc", 0, 10), **_row("solo", "note", 0, 16), **_row("fx", "note", 0, 24), **_row("mute", "note", 0, 32),
              **_row("zero", "note", 0, 40), "cue_prev": "note:0:49", "cue_next": "note:0:50", "bank_prev": "note:0:51", "stop_all": "note:0:52",
              "pause": "note:0:53", "go": "note:0:54"},
         layout=["bank"] * 6 + ["aux", "fx", "lr"],
         note=("표준 모드의 Layer A로 쓰십시오", "Use it in Standard mode, Layer A")),
    dict(id="apc-mini-mk2", name="APC mini mk2", match=["apc mini mk2", "apc mini 2"], preset=True, led_on=1,
         map={**_row("fader", "cc", 0, 48, 9), **_row("mute", "note", 0, 100), "bank_prev": "note:0:112", "bank_next": "note:0:113",
              "go": "note:0:116", "pause": "note:0:117", "stop_all": "note:0:118"},
         layout=["bank"] * 6 + ["aux", "fx", "lr"]),
)]
PRESET = {p.id: p for p in PRESETS}
ORDER = ("smc-mixer", "nanokontrol2", "xtouch-compact", "apc-mini-mk2", "mackie")        # 이름을 견줄 차례 (좁은 이름부터)


# ---------------------------------------------------------------- 저장
class Store:
    """등록한 컨트롤러들. 파일 하나(JSON)로 저장하고, 하나씩 파일로 내보내고 불러온다."""

    def __init__(self, path):
        self.path, self.items = path, []
        self.off = set()             # 함께 쓰지 않게 끈 컨트롤러
        try:
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
            self.items = [Profile(x) for x in d.get("controllers", ())]
            self.off = set(d.get("off", ()))
        except (OSError, ValueError, TypeError, AttributeError):
            pass

    def save(self):
        tmp = self.path + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "controllers": [p.to_dict() for p in self.items], "off": sorted(self.off)}, f, ensure_ascii=False, indent=1)
        os.replace(tmp, self.path)          # 저장하다 꺼져도 예전 파일이 남게

    def put(self, p):
        """새로 넣거나 같은 것을 바꾼다"""
        if not p.id or p.id in PRESET or p.id == "custom":
            base = re.sub(r"[^a-z0-9]+", "-", p.name.lower()).strip("-") or "controller"
            n, new = 2, base if base not in PRESET else base + "-my"
            stem = new
            while any(x.id == new for x in self.items):
                new, n = f"{stem}-{n}", n + 1
            p.id = new
        for i, x in enumerate(self.items):
            if x.id == p.id:
                self.items[i] = p
                break
        else:
            self.items.append(p)
        self.save()
        return p

    def remove(self, pid):
        self.items = [x for x in self.items if x.id != pid]
        self.off.discard(pid)
        self.save()

    def for_port(self, port):
        """포트 이름에 맞는 설정: 직접 등록한 것 → 미리 만든 것 → 매키 방식"""
        for p in reversed(self.items):
            if p.fits(port):
                return p
        for i in ORDER:
            if PRESET[i].fits(port):
                return PRESET[i]
        return None

    @staticmethod
    def export(p, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"gomix_controller": 1, **p.to_dict()}, f, ensure_ascii=False, indent=1)

    @staticmethod
    def load(path):
        """내보낸 파일 → Profile (다른 파일이면 ValueError)"""
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        if not isinstance(d, dict) or not d.pop("gomix_controller", None) or not isinstance(d.get("map"), dict):
            raise ValueError(tr("GoMix 컨트롤러 파일이 아닙니다", "This is not a GoMix controller file"))
        ok = re.compile(r"(cc|note):(\d|1[0-5]):(\d{1,2}|1[01]\d|12[0-7])$|pb:(\d|1[0-5]):0$")
        jobs = re.compile(r"(%s)\.\d{1,2}$|(%s)$" % ("|".join(ROWS), "|".join(SINGLES)))
        for part in ("map", "led"):
            d[part] = {k: v for k, v in (d.get(part) or {}).items() if isinstance(v, str) and ok.match(v) and jobs.match(str(k))}
        d["extra"] = {k: v for k, v in (d.get("extra") or {}).items() if ok.match(str(k)) and jobs.match(str(v))}
        d["name"], d["id"] = str(d.get("name") or "MIDI")[:40], ""
        d["match"] = [str(m)[:60] for m in d.get("match") or ()][:5]
        d["layout"] = [p if p in PLACES else "none" for p in d.get("layout") or ()]
        return Profile(d)


# ---------------------------------------------------------------- 만져서 등록
class Learner:
    """컨트롤러를 만지면 신호를 알아낸다.
    줄(페이더·뮤트·솔로·리버브·노브)마다 맨 왼쪽과 맨 오른쪽만 만지면 사이는 규칙으로 채운다."""
    STEPS = ("fader", "mute", "solo", "fx", "knob")

    def __init__(self, name="", port=""):
        self.name, self.port = name, port
        self.map, self.strips = {}, 0
        self.knob, self.knob_flip = "abs", 1
        self.step, self.side = "fader", 0          # side 0 = 맨 왼쪽, 1 = 맨 오른쪽
        self.first, self.done = None, set()
        self.single = None                         # 한 개짜리(뱅크·GO…)를 배우는 중이면 그 이름
        self.live = None                           # 화면에 보여 줄 마지막 신호 (신호 이름, 값)
        self.trace = []                            # 신호 그래프용 최근 값
        self.message = None                        # 다시 해 달라는 말
        self.reset()

    def reset(self):
        self.seen = {}                             # 신호 이름 → 값들

    @property
    def used(self):
        return set(self.map.values())

    def begin(self, step):
        """줄 고르기 (다시 배울 때는 그 줄을 비운다)"""
        self.step, self.side, self.first, self.single = step, 0, None, None
        self.map = {k: v for k, v in self.map.items() if not k.startswith(step + ".")}
        self.done.discard(step)
        if step == "fader":
            self.strips = 0
        self.message = None
        self.reset()

    def begin_single(self, job):
        self.single = job
        self.map.pop(job, None)
        self.message = None
        self.reset()

    def skip(self):
        self.next_step()

    def next_step(self):
        i = self.STEPS.index(self.step)
        self.side, self.first, self.message = 0, None, None
        self.step = self.STEPS[i + 1] if i + 1 < len(self.STEPS) else None
        self.reset()

    def feed(self, msg):
        """신호 하나를 먹인다 → 무엇인가 정해졌으면 True"""
        src, v = src_of(msg)
        if src is None:
            return False
        if self.live is None or self.live[0] != src:
            self.trace = []
        self.live = (src, v)
        self.trace = (self.trace + [v])[-160:]
        if self.step is None and not self.single:
            return False
        vals = self.seen.setdefault(src, [])
        vals.append(v)
        if len(vals) > 400:
            del vals[:200]
        if self.single:
            return self._single(src, v)
        if self.step == "fader":
            return self._fader(src, vals)
        if self.step == "knob":
            return self._knob(src, vals)
        return self._button(src, v)

    def _taken(self, src):
        """이미 다른 일에 쓴 신호면 알려 주고 넘어간다"""
        for k, s in self.map.items():
            if s == src and not (k.startswith(str(self.step) + ".") and not self.single):
                self.message = tr("이미 다른 자리에 등록된 것입니다", "That one is already used elsewhere")
                self.reset()
                return True
        return False

    def _single(self, src, v):
        if src.startswith("pb") or v <= 0 or self._taken(src):
            return False
        self.map[self.single], self.single = src, None
        self.reset()
        return True

    def _button(self, src, v):
        if src.startswith("pb") or v <= 0:
            return False
        if src in {s for k, s in self.map.items() if k.startswith(("fader.", "knob."))}:
            return False                           # 실수로 스친 페이더·노브
        return False if self._taken(src) else self._take(src)

    def _fader(self, src, vals):
        if src.startswith("note"):                 # 페이더에 손을 댔다는 신호
            return False
        if len(vals) < 4 or max(vals) - min(vals) < 76:         # 끝까지(전체의 60%) 움직여야 페이더로 본다
            return False
        t, ch, n = src.split(":")
        if t == "cc" and int(n) >= 32 and f"cc:{ch}:{int(n) - 32}" in self.seen:
            return False                           # 14비트 신호의 뒷자리
        return self._take(src)

    def _knob(self, src, vals):
        if not src.startswith("cc") or src in {s for k, s in self.map.items() if k.startswith("fader.")}:
            return False
        near = all(1 <= x <= 15 or 49 <= x <= 79 or x >= 113 for x in vals)
        # 돌아가는 노브는 같은 값이 거듭 오고, 끝이 있는 노브는 값이 이어져 변한다
        if len(vals) >= 5 and near and sum(a == b for a, b in zip(vals, vals[1:])) >= max(2, len(vals) * 0.4):
            self.knob = "rel"
            self.knob_flip = 1 if sum(knob_step(x) for x in vals) > 0 else -1       # 오른쪽으로 돌리라고 했다
            return self._take(src)
        if max(vals) - min(vals) >= 40 and len(set(vals)) >= 6:
            self.knob, self.knob_flip = "abs", 1
            return self._take(src)
        return False

    def _take(self, src):
        """맨 왼쪽 → 맨 오른쪽 차례로 정하고, 사이를 채운다"""
        if self.side == 0:
            self.first, self.side = src, 1
            self.map[f"{self.step}.0"] = src
            self.message = None
            self.reset()
            return True
        if src == self.first:
            return False                           # 맨 왼쪽을 또 만짐
        row = self.fill(self.first, src, None if self.step == "fader" else self.strips)
        if row is None:
            self.message = tr("두 신호 사이의 규칙을 찾지 못했습니다. 맨 왼쪽부터 다시 만지십시오", "No pattern between the two. Start again from the leftmost one")
            self.map.pop(f"{self.step}.0", None)
            self.side, self.first = 0, None
            self.reset()
            return True
        self.map.update({f"{self.step}.{i}": s for i, s in enumerate(row)})
        if self.step == "fader":
            self.strips = len(row)
        self.done.add(self.step)
        self.next_step()
        return True

    @staticmethod
    def fill(a, b, strips=None):
        """맨 왼쪽 a와 맨 오른쪽 b 사이를 같은 간격으로 채운다 → 신호 목록 (규칙이 없으면 None)"""
        (ta, ca, na), (tb, cb, nb) = ((t, int(c), int(n)) for t, c, n in (a.split(":"), b.split(":")))
        if ta != tb:
            return None
        if ca == cb and na != nb:
            d, make = nb - na, lambda k: f"{ta}:{ca}:{na + k}"
        elif na == nb and ca != cb:
            d, make = cb - ca, lambda k: f"{ta}:{ca + k}:{na}"
        else:
            return None
        sign, d = (1 if d > 0 else -1), abs(d)
        n = None
        if strips and strips > 1 and d % (strips - 1) == 0:
            n = strips                             # 페이더 수와 맞아떨어지는 간격 (한 칸씩이 아닌 기종도)
        elif d + 1 <= (strips or 16):
            n = d + 1
        elif not strips and d % 7 == 0:
            n = 8
        if n is None:
            return None
        step = d // (n - 1)
        return [make(sign * step * i) for i in range(n)]

    def profile(self, **kw):
        """배운 것으로 설정 만들기"""
        d = dict(id="custom", name=self.name or tr("내 컨트롤러", "My controller"), match=[self.port] if self.port else [], map=self.map,
                 strips=self.strips, knob=self.knob, knob_flip=self.knob_flip)
        d.update(kw)
        return Profile(d)

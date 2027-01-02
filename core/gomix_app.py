# -*- coding: utf-8 -*-
"""GoMix 앱에 여러 컨트롤러와 여러 믹서를 더하는 부분 (윈도우용·맥용 App이 함께 이어받는다)"""
import re
import threading

import mido

import gomix_mixers
import gomix_panel
import gomix_surface
import gomix_windows


def tr(ko, en):          # 앱이 켜질 때 앱의 tr로 바뀐다
    return ko


def port_key(name):
    """포트 이름에서 윈도우가 붙이는 번호와 들어옴·나감 표시를 뗀 이름"""
    n = re.sub(r"\s+\d+$", "", name.strip())
    m = re.match(r"(?i)midi(?:in|out)(\d*)\s*\((.+)\)$", n)          # "MIDIIN2 (X-Touch)"
    if m:
        n = m.group(2) + (f" #{m.group(1)}" if m.group(1) else "")
    return re.sub(r"(?i)\s+(in|out|input|output)$", "", n).lower()


def out_for(name, outs):
    """들어오는 포트에 짝이 되는 나가는 포트 (불·모터 페이더용). 없으면 None"""
    key = port_key(name)
    for o in outs:
        if o == name:
            return o
    for o in outs:
        if port_key(o) == key:
            return o
    word = name.lower().split()[0] if name.split() else name.lower()
    return next((o for o in outs if word in o.lower()), None)


class Names:
    """앱 파일에 있는 이름들을 꺼내 쓴다 (언어를 바꿔도 늘 지금 것)"""

    def __init__(self, g):
        self._g = g

    def __getattr__(self, k):
        try:
            return self._g[k]
        except KeyError:
            raise AttributeError(k) from None


class Extra:
    """함께 쓰는 컨트롤러 한 대"""

    def __init__(self, port, inp, out, bridge):
        self.port, self.inp, self.out, self.bridge = port, inp, out, bridge


class Multi(gomix_panel.Panel):
    """App에 더해지는 것: 등록한 컨트롤러, 함께 쓰는 컨트롤러, 믹서 고르기"""

    def multi_init(self, names, path):
        self.ui = Names(names)
        self.store = gomix_surface.Store(path)
        self.extras, self.tap, self.dev_name = [], None, ""
        self.win_ctl = self.win_mix = None

    def midi_call(self, fn, *a, **k):
        """맥에서는 미디 장치를 한 스레드에서만 다룬다"""
        run = getattr(self.ui, "midi", None)
        return run(fn, *a, **k) if run else fn(*a, **k)

    def inputs(self):
        try:
            return [n for n in self.midi_call(mido.get_input_names) if n]
        except Exception:
            return []

    # ------------------------------------------------ 왼쪽 패널
    def mixer_label(self):
        k = self.mixer_kind.get()
        return tr("자동 (XR18 · MR18 · X32)", "Auto (XR18 · MR18 · X32)") if k == "auto" else gomix_mixers.CARD[k].name

    def show_mixer(self):
        """연결되면 실제로 답한 믹서의 이름, 아니면 고른 이름"""
        o = self.osc
        name = o.name if o is not None and o.real_ok and o.name else self.mixer_label()
        if name != self.mix_btn._text:
            self.mix_btn.configure(text=name)

    def open_controllers(self):
        if self.win_ctl is None or not self.win_ctl.alive:
            self.win_ctl = gomix_windows.Controllers(self)
        self.win_ctl.show()

    def open_mixers(self):
        if self.win_mix is None or not self.win_mix.alive:
            self.win_mix = gomix_windows.Mixers(self)
        self.win_mix.show()

    def close_windows(self):
        for w in (self.win_ctl, self.win_mix):
            if w is not None:
                w.close()

    def set_ip(self, ip):
        st = str(self.ip.cget("state"))
        self.ip.configure(state="normal")
        self.ip.delete(0, "end")
        self.ip.insert(0, ip)
        self.ip.configure(state=st)

    # ------------------------------------------------ 컨트롤러
    def profile_now(self):
        """지금 고른 컨트롤러의 설정"""
        if self.dev_name == str(self.ui.BT_LABEL):
            return gomix_surface.PRESET["smc-mixer"]
        p = self.store.for_port(self.dev_name)
        if p is None:
            self.write(tr(f"처음 보는 컨트롤러라 매키 방식으로 시작합니다: {self.dev_name}", f"New controller, starting in Mackie mode: {self.dev_name}"))
            self.write(tr("  → 페이더가 움직이지 않으면 장비 연동의 '등록'에서 만져서 등록하십시오.", "  → If the faders do nothing, press Register under Devices and teach it by touch."))
            return gomix_surface.PRESET["mackie"].copy(id="custom", motor=False, fader_out=True)
        if p.id != "smc-mixer":
            self.write(tr(f"컨트롤러 설정: {p.name} ({p.summary()})", f"Controller profile: {p.name} ({p.summary()})"))
            if p.note:
                self.write("  → " + tr(*p.note))
        return p

    def start_extras(self):
        """등록해 둔 다른 컨트롤러도 꽂혀 있으면 함께 쓴다"""
        br = self.bridge
        if br is None:
            return
        for port in self.inputs():
            if port == self.dev_name or any(x.port == port for x in self.extras):
                continue
            p = next((x for x in reversed(self.store.items) if x.fits(port)), None)
            if p is None or p.id in self.store.off or "smc" in port.lower() and self.dev_name == str(self.ui.BT_LABEL):
                continue
            out = None
            try:
                name = out_for(port, self.midi_call(mido.get_output_names))
                out = self.midi_call(mido.open_output, name) if name else None
                b = type(br)(br.osc, out, p, br.desk)
                x = Extra(port, None, out, b)
                x.inp = self.midi_call(mido.open_input, port, callback=lambda m, x=x: self.on_extra(x, m))
                self.extras.append(x)
                self.write(tr(f"함께 쓰는 컨트롤러: {p.name} (뱅크 {b.bank + 1}부터)", f"Also using: {p.name} (starting at bank {b.bank + 1})"))
                if br.ready:
                    b.arm_takeover()
                    b.refresh_leds()
            except Exception as e:
                self.write(tr(f"⚠ {p.name}을(를) 열지 못했습니다. 다른 프로그램이 쓰고 있는지 확인하십시오 ({e})", f"⚠ Could not open {p.name}. Check whether another app is using it ({e})"))
                for q in (out,):
                    try:
                        q and self.midi_call(q.close)
                    except Exception:
                        pass

    def on_extra(self, x, msg):
        if self.tap:
            self.tap(x.port, msg)
            return
        try:
            x.bridge.handle(msg)
        except Exception as e:
            print(tr(f"오류: {e}", f"Error: {e}"))

    def stop_extras(self):
        for x in self.extras:
            if self.bridge is not None and x.bridge in self.bridge.desk.bridges:
                self.bridge.desk.bridges.remove(x.bridge)
            for p in (x.inp, x.out):
                try:
                    p and self.midi_call(p.close)
                except Exception:
                    pass
        self.extras = []

    def use_profiles(self):
        """설정을 고친 뒤: 연동 중이면 바로 새 설정으로 바꾼다"""
        br = self.bridge
        if br is None or self.inp is None:
            return
        self.stop_extras()
        new = type(br)(br.osc, br.out, self.profile_now(), br.desk)
        br.desk.bridges.remove(br)
        new.bank = min(br.bank, len(new.BANKS) - 1)
        self.bridge = new
        if new.ready:
            new.arm_takeover()
            new.refresh_leds()
        self.start_extras()

    # ------------------------------------------------ 믹서에서 바뀐 것
    def on_remote(self, address, value):
        """(받는 스레드) 믹서 본체나 다른 앱에서 바뀐 값 → 화면과 컨트롤러에"""
        br, osc = self.bridge, self.osc
        if br is not None and osc is not None and br.desk.apply(address, value):
            osc.mirror(address, value)

    def on_mixer_state(self, up):
        """(받는 스레드) 쓰는 중에 믹서가 끊기거나 다시 연결됨"""
        br, osc = self.bridge, self.osc
        if br is None or osc is None:
            return
        osc.real_ok, osc.lost = up, not up
        if not up:
            print(tr("⚠ 믹서와 연결이 끊겼습니다. 다시 연결하는 중입니다", "⚠ Lost the mixer. Reconnecting"))
            return
        print(tr("믹서와 다시 연결됐습니다 ✔", "Mixer is back ✔"))

        def run():
            br.desk.reload()
            if self.bridge is br:
                self.seed_fake()
        threading.Thread(target=run, daemon=True).start()

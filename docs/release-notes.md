예전 이름이 이슈타 믹서이던 앱입니다. **GoMix**로 이름과 아이콘이 바뀌었고, 이제 여러 미디 컨트롤러와 여러 디지털 믹서를 함께 씁니다. 무료이고, 윈도우용과 맥용 베타가 있습니다.
This is the app that used to be called Issuuta Mixer. It is now **GoMix**, with a new icon, and it works with many MIDI controllers and many digital mixers. It is free, for Windows, with a Mac beta.

| 받을 파일 · File | 내용 · What it is |
|---|---|
| **GoMix-WIN-v3.1.4.zip** | 윈도우 10 · 11용 앱 · The app for Windows 10 and 11 |
| **GoMix-MANUAL-v3.1.4.pdf** | 윈도우용 한국어 설명서 · Windows guide in Korean |
| **GoMix-MANUAL-EN-v3.1.4.pdf** | 윈도우용 영어 설명서 · Windows guide in English |
| **GoMix-MAC-v3.1.4.zip** | 맥용 앱, **베타** (애플 실리콘 · 인텔) · The Mac app, **beta** (Apple silicon and Intel) |
| **GoMix-MAC-MANUAL-v3.1.4.pdf** | 맥용 한국어 설명서 · Mac guide in Korean |
| **GoMix-MAC-MANUAL-EN-v3.1.4.pdf** | 맥용 영어 설명서 · Mac guide in English |

XR18-MIDI-MIXER로 시작하는 두 ZIP은 위의 앱과 같은 파일입니다. 예전 버전에서 새 버전 알림이 뜨게 하려고 예전 이름으로도 올렸습니다. "Source code" 두 개는 개발자용이라 받지 않으셔도 됩니다.
The two ZIPs starting with XR18-MIDI-MIXER are the same apps under the old name, so that older versions still notice the update. You don't need the two "Source code" files.

**바뀐 점**
- **컨트롤러를 만져서 등록합니다.** 페이더가 있는 미디 컨트롤러면 이름을 붙여 저장하고, 여러 대를 함께 쓸 수 있습니다.
- **믹서가 늘었습니다.** Behringer XR18 · X18 · X32, Midas MR18에 Behringer WING과 Allen & Heath Qu · SQ · CQ를 더했습니다.
- **왼쪽 화면을 다섯 섹션으로 다시 짰습니다.** 연동 상태, 장비 연동, 큐 프로그램, 프리젠테이션, 활동 로그입니다.
- **조작할 때 보이기**를 섹션마다 고릅니다. 프리젠테이션 연동도 토글로 끌 수 있습니다.
- 쓰던 설정은 그대로 이어집니다. 맥에서는 이름이 다른 새 앱으로 보여서 **로컬 네트워크**, **블루투스**, **손쉬운 사용** 권한을 다시 물을 수 있습니다. GoMix가 잘 열리면 예전 앱은 지우셔도 됩니다.

**What's new**
- **Register a controller by touching it.** Any MIDI controller with faders can be named and saved, and you can use several together.
- **More mixers.** Behringer WING and Allen & Heath Qu, SQ and CQ join the Behringer XR18, X18 and X32 and the Midas MR18.
- **A new left panel with five sections:** Link status, Devices, Cue app, Presentation and Activity log.
- **Show when used** can be set for each section, and the Presentation link has its own switch.
- Your settings carry over. macOS may treat it as a new app and ask again for **Local Network**, **Bluetooth** and **Accessibility**. Once GoMix opens fine, you can delete the old app.

**아직 확인하지 못한 것 · Not checked yet**
- **XR18이 아닌 믹서는 실제 장비로 확인하지 못했습니다.** 제조사가 공개한 통신 문서로 만들고 가짜 믹서로만 시험했습니다. 이번 파일은 XR18과 SMC-Mixer를 포함해 실제 장비로 다시 확인하지 못했습니다.
- 미리 만든 컨트롤러 설정(매키 방식, nanoKONTROL2, X-Touch Compact, APC mini mk2)도 실제 기기로 확인하지 못했습니다.
- 윈도우용은 가상 컴퓨터(Windows Server 2025)에서 열어 시험했습니다.
- 맥용은 가상 맥에서만 시험한 베타입니다. 실제 맥, 믹서, 컨트롤러, QLab으로는 아직 시험하지 못했습니다.
- **Only the XR18 has ever been used with this app on real hardware.** The other mixers were built from the makers' published documents and tested only with simulated mixers. These files have not been checked again with any real gear, the XR18 and SMC-Mixer included.
- The ready-made controller presets (Mackie-style, nanoKONTROL2, X-Touch Compact, APC mini mk2) have not been checked on the real devices either.
- The Windows version was opened and tested on a virtual computer (Windows Server 2025).
- The Mac version is a beta, tested only on virtual Macs, not yet on a physical Mac or with a real mixer, controller or QLab.

공연에 쓰시기 전에 스피커를 줄이고 리허설에서 먼저 확인해 주십시오.
Before a show, turn the speakers down and try it at a rehearsal.

처음 열 때 윈도우와 맥 모두 경고가 뜹니다. 여는 방법은 [첫 화면 설명](https://github.com/issuuta/smc-x18-bridge#readme)에 그림으로 있습니다.
Both Windows and macOS show a warning the first time. The [guide](https://github.com/issuuta/smc-x18-bridge/blob/main/README.en.md) shows what to do, with pictures.

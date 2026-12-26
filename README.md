<div align="center">

<img src="assets/SMC-X18.png" width="88" alt="앱 아이콘">

# XR18 무선 믹서 컨트롤러 앱

**3만 원대 컨트롤러의 진짜 페이더로 Behringer XR18 · X18을 조작하는 무료 윈도우 프로그램**

<a href="https://github.com/issuuta/smc-x18-bridge/releases/latest/download/XR18-MIDI-MIXER-WIN-v1.8.0.zip"><img src="docs/images/download-button.png" width="480" alt="윈도우용 받기 v1.8.0"></a>

### [그림 설명서 PDF 보기](docs/XR18-MIDI-MIXER-MANUAL-v1.8.0.pdf)

**PC에서 쓰는 프로그램이에요.** 휴대폰으로 보고 계시면 이 주소를 PC로 보내서 열어 주세요.

<img src="docs/images/main.png" width="900" alt="앱 화면. 왼쪽은 연결 설정, 오른쪽은 채널 페이더">

</div>

## 준비물

1. **윈도우 10·11 노트북이나 PC**
2. **Behringer XR18 또는 X18** 디지털 믹서
3. **M-VAVE SMC-Mixer** 컨트롤러 (페이더 8개, 노브 8개, 블루투스·USB)
   [알리익스프레스 상품 보기](https://www.aliexpress.com/item/1005007476672663.html) · 저는 3만 원대에 샀고, 가격은 수시로 바뀌어요. 광고나 제휴 링크가 아니에요.
4. **X AIR Edit**: 베링거가 무료로 주는 XR18 전용 믹서 프로그램
   [베링거 공식 페이지에서 받기](https://www.behringer.com/en/products/0605-AAD?tab=downloads)

믹서나 컨트롤러가 아직 없어도 앱을 켜서 화면을 볼 수 있어요.

## 따라 하기

### 1. 내려받기

맨 위의 초록색 **윈도우용 받기**를 누르세요. 브라우저가 드문 파일이라고 물으면 **유지**를 고르세요.

<img src="docs/images/step1-download.png" width="820" alt="1. 받기 버튼 누르기, 2. 다운로드 폴더 열기">

### 2. 압축 풀고 열기

받은 ZIP 파일을 마우스 오른쪽 버튼으로 눌러 **압축 풀기**를 하고, 풀린 폴더에서 **XR18-MIDI-MIXER(WIN) v1.8.0.exe**를 더블클릭하세요. 설치 과정은 따로 없어요.

<img src="docs/images/step2-unzip.png" width="820" alt="1. 오른쪽 버튼으로 압축 풀기, 2. 풀린 폴더에서 앱 더블클릭">

### 3. 처음 한 번, 윈도우 경고 지나가기

"Windows의 PC 보호" 파란 창이 뜨면 **추가 정보**, **실행**을 차례로 누르세요.

<img src="docs/images/step3-warning.png" width="820" alt="1. 추가 정보 누르기, 2. 실행 누르기">

> **왜 경고가 뜨나요?** 개인이 만든 무료 앱이라 유료 개발자 인증서로 서명하지 않았어요. 그래서 윈도우가 누가 만들었는지 확인할 수 없다고 알려 주는 거예요. 소스 코드는 이 페이지에 모두 공개돼 있어요. 꼭 이 페이지에서 받은 파일만 여시고, 걱정되면 열지 않으셔도 돼요.

### 4. 네트워크 허용하기

네트워크를 쓰도록 허용할지 물으면 **허용**을 누르세요. 믹서를 찾는 데 필요해요.

<img src="docs/images/step4-firewall.png" width="820" alt="네트워크 사용을 허용하는 창">

### 5. X AIR Edit 설치하기

1. [베링거 XR18 공식 페이지의 Downloads](https://www.behringer.com/en/products/0605-AAD?tab=downloads)를 여세요.
2. **X AIR Edit**의 **Windows**용을 받아 압축을 풀고 여세요.

검색하면 비공식 사이트가 많이 나와요. **꼭 베링거 공식 페이지(behringer.com)에서 받으세요.**

이 앱은 믹서와 직접 통신해요. X AIR Edit은 믹서의 전체 화면을 보고 세밀하게 만질 때 함께 써요.

### 6. 믹서와 연결하기

PC와 믹서가 같은 네트워크에 있으면 돼요.

<img src="docs/images/step5-connect.png" width="820" alt="SMC-Mixer는 USB나 블루투스로 PC에, PC는 와이파이나 랜선으로 XR18에 연결">

공유기가 없으면 믹서의 자체 와이파이에 붙이세요. 암호를 따로 정하지 않았다면 바로 붙어요.

<img src="docs/images/step6-wifi.png" width="820" alt="1. 믹서의 REMOTE 스위치를 ACCESS POINT로, 2. PC 와이파이에서 XR18 고르기">

### 7. 컨트롤러 연결하고 시작하기

1. SMC-Mixer를 켜고 **USB 선**으로 PC에 꽂으세요. 블루투스로 쓰려면 BT 불이 깜박이는 상태로 두세요.
2. 앱의 **컨트롤러** 칸에서 SMC-Mixer나 블루투스를 고르세요. 목록에 없으면 옆의 ↻를 누르세요.
3. **연동 시작**을 누르세요. **X18 믹서**가 "연결됨"으로 바뀌면 끝이에요.

<img src="docs/images/step7-start.png" width="820" alt="컨트롤러를 고르고 연동 시작을 누르는 화면과 연결된 화면">

믹서의 자체 와이파이에 붙었다면 X18 IP는 `192.168.1.1` 그대로 두세요. 다른 네트워크라면 앱이 믹서를 스스로 찾아요. "가상 모드"는 믹서를 찾지 못했다는 뜻이에요.

### 8. X AIR Edit과 같이 쓰기

왼쪽 아래 **자동 화면 전환**에서 컨트롤러를 만질 때 앞으로 나올 화면을 고르세요.

- **이 앱:** 이 앱의 페이더 화면이 앞으로 나와요. 처음에는 이쪽으로 되어 있어요.
- **X-AIR Edit:** 켜 둔 X AIR Edit 창이 맨 앞으로 나와요.

<img src="docs/images/step8-xair.png" width="820" alt="자동 화면 전환에서 X-AIR Edit을 고르는 화면">

> 공연에 쓰기 전에 꼭 리허설에서 먼저 확인해 주세요. 공연 중에는 USB 연결을 권해요.

## 버튼 배치

<img src="docs/images/buttons.png" width="820" alt="SMC-Mixer 버튼 배치 그림">

| SMC-Mixer | 하는 일 |
|---|---|
| 페이더 1~5 | 채널 볼륨. 앱 화면 위의 **뱅크**를 누르면 1\~5, 6\~10, 11\~15, 16번 채널로 바뀌어요 |
| 페이더 6 · 7 · 8 | AUX · FX1(리버브) · 메인 볼륨으로 고정 |
| 노브 1~5 | 채널 게인 |
| 노브 6 · 7 · 8 | AUX 게인 · FX1 볼륨 · 메인 볼륨 |
| M · S | 뮤트 · 솔로 (8번 솔로는 없어요) |
| R | 채널마다 리버브 켜고 끄기. 8번은 리버브 전체 |
| 네모 버튼 1~7 | 볼륨을 0 dB로 |
| ◀ ▶ | 슬라이드 넘기기 (PowerPoint, Canva, 브라우저) |
| ▲ ▼ | PC 볼륨 |
| 재생 버튼 줄 | GoPause 또는 MultiPlay의 음악 큐 조작. **큐 프로그램 연동**을 켜야 해요 |

**노브 아래 불이 깜박이면** 페이더 위치가 실제 볼륨과 다르다는 뜻이에요. 실제 위치까지 움직이면 그때부터 따라가서, 소리가 갑자기 커지지 않아요.

## 안 될 때

- **믹서가 "가상 모드"예요:** PC가 믹서와 같은 와이파이나 랜선에 있는지 보세요. 그래도 안 되면 X AIR Edit의 Setup에 보이는 믹서 IP를 **X18 IP** 칸에 직접 넣으세요.
- **네트워크 허용을 놓쳤어요:** 윈도우 설정에서 "방화벽을 통해 앱 허용"을 찾아 이 앱을 켜세요.
- **블루투스가 안 붙어요:** 휴대폰 같은 다른 기기와의 연결을 끊고, SMC-Mixer를 껐다 켠 뒤 다시 하세요.
- **X AIR Edit이 앞으로 안 나와요:** X AIR Edit을 먼저 켜고, 자동 화면 전환이 켜져 있는지 보세요.

문의나 오류는 위쪽 **Issues**에 남겨 주세요. 앱의 활동 기록에 나온 문구를 함께 적어 주시면 찾기 쉬워요.

## 알아 두세요

- 앱을 켤 때 새 버전이 있으면 왼쪽 위에 한 줄로 알려 줘요. **받기**를 누를 때만 내려받고, 스스로 바뀌지 않아요. 인터넷이 없어도 평소처럼 켜져요.
- 화면은 한국어만 있어요.
- 제가 직접 연결해 쓴 믹서는 **XR18**이에요. X18은 같은 방식으로 통신하지만 직접 확인하지 못했고, XR16·XR12와 X32는 확인하지 않았어요.
- 이번 버전은 새 버전 알림을 더한 것이고, 믹서 조작 부분은 이전 버전과 같아요. 이번 파일로 실제 장비까지 다시 확인하지는 못했어요.
- MultiPlay 연동은 실제 MultiPlay에서 확인하지 못했어요. MultiPlay의 OSC Control에서 포트 8000을 켜야 해요.
- 맥용은 나중에 나올 수 있지만 정해진 날짜는 없어요.

---

## 개발자용

- **구조:** SMC-Mixer(Mackie Control MIDI, USB 또는 BLE-MIDI) → 이 프로그램 → X AIR 믹서(OSC, UDP 10024)
- **소스:** [`win/`](win/)
- **직접 만들기:** 윈도우에 Python 3.11을 깔고 `win/build-win.bat`을 실행하세요.
- **쓰는 라이브러리:** mido, python-rtmidi, python-osc, bleak. 자세한 고지는 [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt)에 있어요.

Claude와 함께 만들었어요.

## English

A free Windows app that turns the inexpensive **M-VAVE SMC-Mixer** MIDI controller into a hands-on fader surface for the **Behringer XR18 / X18** digital mixer, over USB or Bluetooth.

- Faders, preamp gain, mute, solo, reverb send, and one-press 0 dB, with soft takeover so levels never jump
- Slide control (PowerPoint, Canva, browser), cue control (GoPause or MultiPlay), and system volume
- Can bring X AIR Edit to the front whenever you touch the controller. Get X AIR Edit from [Behringer's own page](https://www.behringer.com/en/products/0605-AAD?tab=downloads)
- Works without a mixer through a built-in virtual mixer
- Checks this repository once at launch and shows a one-line notice when a newer release exists. It never updates itself.

Windows 10/11. The interface is in Korean. The build is not code-signed, so Windows shows a warning the first time you open it.

## 라이선스 · License

[MIT](LICENSE) © 2026 issuuta. 누구나 쓰고 고치고 나눌 수 있어요. 문제가 생겨도 만든 사람은 책임지지 않아요.

Behringer, M-VAVE를 비롯해 여기 나온 회사들과 관계없는 개인 프로젝트이고, 이름은 각 회사의 상표예요. Not affiliated with or endorsed by Behringer, M-VAVE, or any other company named here.

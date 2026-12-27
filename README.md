<div align="center">

**한국어** · [English](README.en.md)

<img src="assets/SMC-X18.png" width="88" alt="앱 아이콘">

# XR18 무선 믹서 컨트롤러 앱

**3만 원대 컨트롤러의 진짜 페이더로 Behringer XR18 · X18을 조작하는 무료 프로그램 (윈도우 · 맥 베타)**

<a href="https://github.com/issuuta/smc-x18-bridge/releases/latest/download/XR18-MIDI-MIXER-WIN-v1.9.0.zip"><img src="docs/images/download-button.png" width="480" alt="윈도우용 받기 v1.9.0"></a>

<a href="https://github.com/issuuta/smc-x18-bridge/releases/latest/download/XR18-MIDI-MIXER-MAC-v1.9.0.zip"><img src="docs/images/mac/download-button.png" width="480" alt="맥용 베타 받기 v1.9.0"></a>

맥용은 **베타**예요. 가상 맥에서만 시험했고, 실제 XR18과 컨트롤러로는 아직 시험하지 못했어요.

### 그림 설명서 PDF: [윈도우용](docs/XR18-MIDI-MIXER-MANUAL-v1.9.0.pdf) · [맥용 베타](docs/XR18-MIDI-MIXER-MAC-MANUAL-v1.9.0.pdf)

**컴퓨터에서 쓰는 프로그램이에요.** 휴대폰으로 보고 계시면 이 주소를 컴퓨터로 보내서 열어 주세요.

<img src="docs/images/main.png" width="900" alt="앱 화면. 왼쪽은 연결 설정, 오른쪽은 채널 페이더">

</div>

## 준비물

1. **윈도우 10·11 PC** 또는 **맥** (맥용 베타, 애플 실리콘과 인텔 모두. macOS 15와 26에서 열어 봤어요)
2. **Behringer XR18 또는 X18** 디지털 믹서
3. **M-VAVE SMC-Mixer** 컨트롤러 (페이더 8개, 노브 8개, 블루투스·USB)
   [알리익스프레스 상품 보기](https://www.aliexpress.com/item/1005007476672663.html) · 저는 3만 원대에 샀고, 가격은 수시로 바뀌어요. 광고나 제휴 링크가 아니에요.
4. **X AIR Edit**: 베링거가 무료로 주는 XR18 전용 믹서 프로그램
   [베링거 공식 페이지에서 받기](https://www.behringer.com/en/products/0605-AAD?tab=downloads)

믹서나 컨트롤러가 아직 없어도 앱을 켜서 화면을 볼 수 있어요.

## 따라 하기

**맥은** 1~4번 대신 [맥에서 처음 열기](#맥에서-처음-열기)를 보고, 5번부터 똑같이 하세요.

### 1. 내려받기

맨 위의 초록색 **윈도우용 받기**를 누르세요. 브라우저가 드문 파일이라고 물으면 **유지**를 고르세요.

<img src="docs/images/step1-download.png" width="820" alt="1. 받기 버튼 누르기, 2. 다운로드 폴더 열기">

### 2. 압축 풀고 열기

받은 ZIP 파일을 마우스 오른쪽 버튼으로 눌러 **압축 풀기**를 하고, 풀린 폴더에서 **XR18-MIDI-MIXER(WIN) v1.9.0.exe**를 더블클릭하세요. 설치 과정은 따로 없어요.

<img src="docs/images/step2-unzip.png" width="820" alt="1. 오른쪽 버튼으로 압축 풀기, 2. 풀린 폴더에서 앱 더블클릭">

### 3. 처음 한 번, 윈도우 경고 지나가기

"Windows의 PC 보호" 파란 창이 뜨면 **추가 정보**, **실행**을 차례로 누르세요.

<img src="docs/images/step3-warning.png" width="820" alt="1. 추가 정보 누르기, 2. 실행 누르기">

> **왜 경고가 뜨나요?** 개인이 만든 무료 앱이라 유료 개발자 인증서로 서명하지 않았어요. 그래서 윈도우가 누가 만들었는지 확인할 수 없다고 알려 주는 거예요. 소스 코드는 이 페이지에 모두 공개돼 있어요. 꼭 이 페이지에서 받은 파일만 여시고, 걱정되면 열지 않으셔도 돼요.

### 4. 네트워크 허용하기

네트워크를 쓰도록 허용할지 물으면 **허용**을 누르세요. 믹서를 찾는 데 필요해요.

<img src="docs/images/step4-firewall.png" width="820" alt="네트워크 사용을 허용하는 창">

### 맥에서 처음 열기

1. **맥용 베타 받기**로 받은 `XR18-MIDI-MIXER-MAC-v1.9.0.zip`을 더블클릭해서 풀고, 앱을 Finder의 **응용 프로그램** 폴더로 옮기세요.

<img src="docs/images/mac/step1-install.png" width="820" alt="1. ZIP을 더블클릭해서 풀기, 2. 응용 프로그램으로 옮기기">

2. 응용 프로그램 폴더에서 앱을 한 번 열고, 안내 창에서 **완료**를 누르세요. **휴지통으로 이동**은 누르지 마세요.
3. **시스템 설정 > 개인정보 보호 및 보안**에서 아래로 내려 **그래도 열기**를 누르세요. 이 버튼은 앱을 열어 본 뒤 약 1시간 동안만 보여요.
4. 다시 묻는 창에서 **그래도 열기**(또는 **열기**)를 누르고 맥 로그인 암호를 입력하세요.

<img src="docs/images/mac/step2-open.png" width="820" alt="1. 완료 누르기, 2. 설정에서 그래도 열기">

다음부터는 더블클릭으로 바로 열려요. 이 순서는 [애플 공식 안내](https://support.apple.com/ko-kr/102445)와 같아요. 맥의 보안 기능을 끌 필요는 없어요.

5. 맥이 물어보는 권한을 허용하세요. **로컬 네트워크**는 믹서를 찾는 데 꼭 필요하고, **블루투스**는 무선 연결과 배터리 표시에 써요. 슬라이드를 넘기거나 고퍼즈를 조작하려면 **시스템 설정 > 개인정보 보호 및 보안 > 손쉬운 사용**에서 이 앱을 켜세요.

<img src="docs/images/mac/main.png" width="820" alt="맥에서 연습용 믹서에 연결한 앱 화면">

### 5. X AIR Edit 설치하기

1. [베링거 XR18 공식 페이지의 Downloads](https://www.behringer.com/en/products/0605-AAD?tab=downloads)를 여세요.
2. **X AIR Edit**의 **Windows**용(맥은 **macOS**용)을 받아 압축을 풀고 여세요.

검색하면 비공식 사이트가 많이 나와요. **꼭 베링거 공식 페이지(behringer.com)에서 받으세요.**

이 앱은 믹서와 직접 통신해요. X AIR Edit은 믹서의 전체 화면을 보고 세밀하게 만질 때 함께 써요.

### 6. 믹서와 연결하기

컴퓨터와 믹서가 같은 네트워크에 있으면 돼요.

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
| ◀ ▶ | 슬라이드 넘기기 (PowerPoint, Canva, 브라우저. 맥은 Keynote도) |
| ▲ ▼ | 컴퓨터 볼륨 |
| 재생 버튼 줄 | 음악 큐 조작. 윈도우는 [GoPause](https://github.com/issuuta/gopause)나 MultiPlay, 맥은 QLab이나 GoPause. **큐 프로그램 연동**을 켜야 해요 |

**노브 아래 불이 깜박이면** 페이더 위치가 실제 볼륨과 다르다는 뜻이에요. 실제 위치까지 움직이면 그때부터 따라가서, 소리가 갑자기 커지지 않아요.

## 안 될 때

- **믹서가 "가상 모드"예요:** PC가 믹서와 같은 와이파이나 랜선에 있는지 보세요. 그래도 안 되면 X AIR Edit의 Setup에 보이는 믹서 IP를 **X18 IP** 칸에 직접 넣으세요.
- **네트워크 허용을 놓쳤어요:** 윈도우 설정에서 "방화벽을 통해 앱 허용"을 찾아 이 앱을 켜세요.
- **맥에서 믹서를 못 찾아요:** 시스템 설정 > 개인정보 보호 및 보안 > **로컬 네트워크**에서 이 앱이 켜져 있는지 보세요. 켜져 있는데도 안 되면 믹서 IP를 직접 넣으세요.
- **맥에서 "암호 확인"이 보여요:** QLab의 Workspace Settings > Network > OSC Access에 보이는 숫자 4자리를 **QLab 암호** 칸에 넣으세요. 저장하지 않으니 앱을 켤 때마다 넣어야 해요.
- **블루투스가 안 붙어요:** 휴대폰 같은 다른 기기와의 연결을 끊고, SMC-Mixer를 껐다 켠 뒤 다시 하세요.
- **X AIR Edit이 앞으로 안 나와요:** X AIR Edit을 먼저 켜고, 자동 화면 전환이 켜져 있는지 보세요.

문의나 오류는 위쪽 **Issues**에 남겨 주세요. 앱의 활동 기록에 나온 문구를 함께 적어 주시면 찾기 쉬워요.

## 알아 두세요

- 앱을 켤 때 새 버전이 있으면 왼쪽 위에 한 줄로 알려 줘요. **받기**를 누를 때만 내려받고, 스스로 바뀌지 않아요. 인터넷이 없어도 평소처럼 켜져요.
- 화면은 **한국어와 영어**로 볼 수 있어요. 컴퓨터의 언어가 한국어면 한국어로, 아니면 영어로 켜져요. 왼쪽 위의 **한 · EN**을 누르면 바뀌고, 다음에 켤 때도 그대로예요. 연동 중에는 바꿀 수 없어요.
- 제가 직접 연결해 쓴 믹서는 **XR18**이에요. X18은 같은 방식으로 통신하지만 직접 확인하지 못했고, XR16·XR12와 X32는 확인하지 않았어요.
- 윈도우용 1.9.0은 영어 화면을 더한 것이고, 믹서 조작 부분은 이전 버전과 같아요. 이번 파일로 실제 장비까지 다시 확인하지는 못했어요.
- MultiPlay 연동은 실제 MultiPlay에서 확인하지 못했어요. MultiPlay의 OSC Control에서 포트 8000을 켜야 해요.
- **맥용 베타에서 시험한 것:** GitHub의 가상 맥(애플 실리콘 macOS 15·26, 인텔 macOS 15)에서 앱을 열고, 연습용 믹서와 연습용 QLab으로 페이더와 버튼을 시험했어요. 맥용 GoPause 베타는 재생, 일시정지, 정지, 큐 고르기까지 됐어요.
- **맥용 베타에서 아직 못 한 것:** 실제 맥, 실제 XR18과 X18, 실제 SMC-Mixer(USB, 블루투스, 배터리), 실제 QLab과 X AIR Edit으로는 시험하지 못했어요. 믹서를 스스로 찾는 기능도 맥에서는 끝까지 확인하지 못했으니, 못 찾으면 믹서 IP를 직접 넣으세요.

---

## 개발자용

- **구조:** SMC-Mixer(Mackie Control MIDI, USB 또는 BLE-MIDI) → 이 프로그램 → X AIR 믹서(OSC, UDP 10024)
- **소스:** 윈도우용 [`win/`](win/), 맥용 [`mac/`](mac/)
- **직접 만들기:** 윈도우에 Python 3.11을 깔고 `win/build-win.bat`을 실행하세요. 맥은 python.org의 Python 3.12를 깔고 `mac/build-mac.sh`를 실행하세요.
- **쓰는 라이브러리:** mido, python-rtmidi, python-osc, bleak, 맥용은 PyObjC도. 자세한 고지는 [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt)에 있어요.

Claude와 함께 만들었어요.

## English

The full guide with pictures is here: **[README.en.md](README.en.md)**. The app runs in English and Korean.

## 라이선스 · License

[MIT](LICENSE) © 2026 issuuta. 누구나 쓰고 고치고 나눌 수 있어요. 문제가 생겨도 만든 사람은 책임지지 않아요.

Behringer, M-VAVE를 비롯해 여기 나온 회사들과 관계없는 개인 프로젝트이고, 이름은 각 회사의 상표예요. Not affiliated with or endorsed by Behringer, M-VAVE, or any other company named here.

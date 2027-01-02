# 변경 기록 · Changelog

## 3.1.4

- 왼쪽 아래에 만든 곳 이슈타(issuuta)를 작게 적었습니다.
- 맥에서 둥근 단추와 토글이 각져 보이던 것을 고치고, 왼쪽 패널의 글자를 윈도우와 비슷한 크기로 키웠습니다.
- 컨트롤러를 뽑는 순간 이름 없는 장치가 목록에 섞이지 않게 했습니다.

## 3.1.3

- 토글은 연동을 켜고 끄는 데만 쓰고, 섹션 제목 줄의 오른쪽 끝 한 자리에 맞췄습니다. 옆의 글자는 뺐고, 마우스를 올려 두면 상태가 보입니다.
- **조작할 때 보이기**는 체크박스로 바꿨습니다. 세 섹션 모두 맨 아랫줄 왼쪽에 있고, 저장해 둔 값은 그대로입니다.

## 3.1.2

- 프리젠테이션에도 연동 켜짐, 꺼짐 토글을 넣었습니다. 끄면 ◀ ▶를 눌러도 키를 보내지 않습니다. 처음에는 켜져 있습니다.

## 3.1.1

- 맨 위의 로고, 이름, 버전을 한 줄에 놓았습니다.

## 3.1.0

- 왼쪽 패널을 다섯 섹션으로 다시 짰습니다: 연동 상태, 장비 연동, 큐 프로그램, 프리젠테이션, 활동 로그.
- 칸과 버튼의 높이, 자리, 켜짐 색을 모든 섹션에서 같게 맞췄습니다.
- 처음 쓰면 큐 프로그램은 GoPause입니다. 전부터 고른 프로그램은 그대로입니다.
- **조작할 때 보이기:** 장비 연동, 큐 프로그램, 프리젠테이션에서 따로 켭니다. 켜면 만진 것의 화면이 앞에 보이고, 끄면 보던 화면 그대로입니다. 키보드 입력은 쓰던 프로그램에 남습니다.
- 활동 로그와 페이더 화면은 접을 수 있습니다.
- 버튼 설명은 물음표에 마우스를 올리거나 누르면 보입니다.
- 연결된 믹서의 이름과 주소는 장비 연동에, 배터리는 값을 읽었을 때 상태 옆에 보입니다.

## 3.0.0 (Windows · Mac 베타 beta)

- **미디 컨트롤러를 만져서 등록**합니다. 이름을 붙여 저장하고, 여러 대를 함께 쓰고, 파일로 내보냅니다.
- **믹서가 늘었습니다:** Allen & Heath Qu, SQ, CQ와 Behringer WING. 화면이 믹서에 있는 기능에 맞춰 바뀝니다. 실제 장비로는 확인하지 못했습니다.
- 믹서 본체에서 바꾼 값이 화면과 컨트롤러의 불, 모터 페이더에 나타납니다.
- **Register MIDI controllers by touching them.** Name them, use several together and export them to a file.
- **More mixers:** Allen & Heath Qu, SQ and CQ, and Behringer WING. The view fits what each mixer has. Not checked with real hardware.
- Changes made on the mixer show up in the view, on the controller's lights and on motor faders.

## 2.1.0 (Windows · Mac 베타 beta)

- 이름을 **GoMix**로 바꾸고 아이콘을 새로 그렸습니다. 예전 설정은 그대로 이어집니다.
- 믹서를 조작하는 부분은 2.0.0과 같습니다. 실제 장비로는 아직 확인하지 못했습니다.
- The app is now called **GoMix** and has a new icon. Existing settings carry over.
- The mixing part is the same as in 2.0.0. Not checked with real hardware yet.

## 2.0.0 (Windows · Mac 베타 beta)

- 이름을 **이슈타 믹서**로 바꿨습니다. 예전 설정은 그대로 이어집니다.
- Midas MR18과 Behringer X32를 조작할 수 있습니다. 실제 MR18과 X32로는 아직 확인하지 못했습니다.
- 윈도우용도 믹서의 값을 다 읽기 전에는 페이더를 보내지 않습니다. 맥용에는 1.9.0부터 있던 동작입니다.
- 화면 안내 말투를 다듬었습니다.
- The app is now called **Issuuta Mixer**. Existing settings carry over.
- Works with the Midas MR18 and Behringer X32. Not checked on a real MR18 or X32 yet.
- The Windows app now also waits until it has read the mixer before sending fader moves, as the Mac app has since 1.9.0.

## Mac 1.9.0 베타 · beta

- 가상 맥에서만 시험했습니다. 실제 XR18, 컨트롤러, QLab으로는 아직 시험하지 못했습니다.
- 윈도우용 1.9.0과 같은 기능을 맥에서 씁니다. 애플 실리콘과 인텔 맥에서 같은 파일을 씁니다.
- 큐 프로그램은 QLab과 GoPause 중에서 고릅니다. QLab 5의 암호를 넣는 칸이 있습니다.
- 믹서가 늦게 켜지거나 네트워크 허용이 늦어도 스스로 이어 주고, 이때 볼륨이 튀지 않습니다.
- Tested on virtual Macs only, not yet with a real XR18, controller or QLab.
- The same features as Windows 1.9.0. One file for Apple silicon and Intel Macs.
- Choose QLab or GoPause as the cue app. There is a box for the QLab 5 passcode.
- Connects by itself when the mixer or the network permission comes late, without a jump in level.

## Windows 1.9.0

- 화면을 한국어와 영어로 볼 수 있습니다. 왼쪽 위의 **한 · EN**으로 바꾸고, 처음에는 윈도우 표시 언어를 따릅니다.
- 믹서를 조작하는 부분은 1.8.0과 같습니다.
- The app now runs in English and Korean. Switch with **한 · EN** at the top left. On first start it follows the Windows display language.
- The mixing part is the same as in 1.8.0.

## Windows 1.8.0 (첫 공개 · First public release)

- 켤 때 새 버전이 있으면 왼쪽 위에 한 줄로 알려 줍니다. **받기**를 누를 때만 내려받고, 스스로 바뀌거나 다시 켜지지 않습니다.
- 인터넷이 없어도 평소처럼 켜집니다.
- Shows one line at launch when a newer version exists. It never updates itself, and works without internet.

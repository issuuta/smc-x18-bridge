# 변경 기록 · Changelog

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

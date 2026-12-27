<div align="center">

[한국어](README.md) · **English**

<img src="assets/SMC-X18.png" width="88" alt="App icon">

# XR18 Wireless Mixer Controller

**A free app for Windows, with a Mac beta, that lets you mix a Behringer XR18 or X18 with real faders, using a low-cost controller**

<a href="https://github.com/issuuta/smc-x18-bridge/releases/latest/download/XR18-MIDI-MIXER-WIN-v1.9.0.zip"><img src="docs/images/en/download-button.png" width="480" alt="Download for Windows v1.9.0"></a>

<a href="https://github.com/issuuta/smc-x18-bridge/releases/latest/download/XR18-MIDI-MIXER-MAC-v1.9.0.zip"><img src="docs/images/mac/en/download-button.png" width="480" alt="Download Mac beta v1.9.0"></a>

The Mac version is a **beta**. It has only been tested on virtual Macs, not yet with a real XR18 or controller.

### Picture guides (PDF): [Windows](docs/XR18-MIDI-MIXER-MANUAL-EN-v1.9.0.pdf) · [Mac beta](docs/XR18-MIDI-MIXER-MAC-MANUAL-EN-v1.9.0.pdf)

**This app runs on a computer.** If you are reading this on a phone, send the link to your computer and open it there.

<img src="docs/images/en/main.png" width="900" alt="The app window: connection settings on the left, channel faders on the right">

</div>

## What you need

1. **A Windows 10 or 11 PC**, or **a Mac** (beta, Apple silicon and Intel, opened on macOS 15 and 26)
2. **A Behringer XR18 or X18** digital mixer
3. **An M-VAVE SMC-Mixer** controller (8 faders, 8 knobs, Bluetooth and USB)
   [See it on AliExpress](https://www.aliexpress.com/item/1005007476672663.html) · I paid somewhere in the 30,000 won range in Korea, and the price changes often. This is not an ad or an affiliate link.
4. **X AIR Edit**, Behringer's own free mixer software for the XR18
   [Get it from Behringer](https://www.behringer.com/en/products/0605-AAD?tab=downloads)

No mixer or controller yet? You can still open the app and look around.

## Step by step

**On a Mac**, follow [First start on a Mac](#first-start-on-a-mac) instead of steps 1 to 4, then continue from step 5.

### 1. Download

Click the green **Download for Windows** button at the top. If your browser says the file is not commonly downloaded, choose **Keep**.

<img src="docs/images/en/step1-download.png" width="820" alt="1. Click the download button, 2. Open Downloads">

### 2. Unzip and open

Right-click the ZIP file and choose **Extract All**. In the new folder, double-click **XR18-MIDI-MIXER(WIN) v1.9.0.exe**. There is nothing to install.

<img src="docs/images/en/step2-unzip.png" width="820" alt="1. Right-click and extract, 2. Double-click the app">

### 3. Get past the Windows warning (first time only)

If a blue "Windows protected your PC" window appears, click **More info**, then **Run anyway**.

<img src="docs/images/en/step3-warning.png" width="820" alt="1. Click More info, 2. Click Run anyway">

> **Why the warning?** This is a free app made by one person, and it is not signed with a paid developer certificate, so Windows cannot tell who made it. All of the source code is on this page. Only open a copy you downloaded from here, and if you are not comfortable with it, you don't have to open it.

### 4. Allow network access

If Windows asks about network access, click **Allow**. The app needs it to find the mixer.

<img src="docs/images/en/step4-firewall.png" width="820" alt="Allowing network access">

### First start on a Mac

1. Click **Download Mac beta**, double-click `XR18-MIDI-MIXER-MAC-v1.9.0.zip` to unpack it, and move the app to **Applications** in the Finder.

<img src="docs/images/mac/en/step1-install.png" width="820" alt="1. Double-click the ZIP, 2. Move the app to Applications">

2. Open the app once from Applications and click **Done** in the warning. Do not click **Move to Trash**.
3. Open **System Settings > Privacy & Security**, scroll down and click **Open Anyway**. The button is there for about an hour after you try to open the app.
4. In the next window, click **Open Anyway** (or **Open**) and enter your Mac login password.

<img src="docs/images/mac/en/step2-open.png" width="820" alt="1. Click Done, 2. Open Anyway in Settings">

After that, a double-click is enough. These are the steps in [Apple's own guide](https://support.apple.com/en-us/102445). You do not need to turn off any Mac security feature.

5. Allow what macOS asks for. **Local Network** is needed to find the mixer. **Bluetooth** is for the wireless connection and the battery level. To change slides or control GoPause, turn this app on in **System Settings > Privacy & Security > Accessibility**.

<img src="docs/images/mac/en/main.png" width="820" alt="The app on a Mac, connected to a simulated mixer">

### 5. Install X AIR Edit

1. Open [Downloads on Behringer's XR18 page](https://www.behringer.com/en/products/0605-AAD?tab=downloads).
2. Download **X AIR Edit** for **Windows** (on a Mac, for **macOS**), unzip it and open it.

A web search turns up many unofficial sites. **Please download it only from behringer.com.**

This app talks to the mixer directly. X AIR Edit is there for when you want to see the whole mixer and make detailed changes.

### 6. Connect to the mixer

The computer and the mixer need to be on the same network.

<img src="docs/images/en/step5-connect.png" width="820" alt="The SMC-Mixer connects to the PC by USB or Bluetooth, and the PC connects to the XR18 by Wi-Fi or network cable">

No router? Join the mixer's own Wi-Fi. Unless you set a password on it, it connects right away.

<img src="docs/images/en/step6-wifi.png" width="820" alt="1. Set the REMOTE switch to ACCESS POINT, 2. Pick XR18 in the PC Wi-Fi list">

### 7. Connect the controller and start

1. Switch on the SMC-Mixer and plug it into the PC with a **USB cable**. For Bluetooth, leave it with the BT light blinking.
2. In the app, choose SMC-Mixer or Bluetooth next to **Controller**. If it is not in the list, press ↻.
3. Press **Start link**. When **X18 mixer** shows "Online", you are ready.

<img src="docs/images/en/step7-start.png" width="820" alt="Choosing the controller and pressing Start link, then the connected screen">

On the mixer's own Wi-Fi, leave X18 IP at `192.168.1.1`. On any other network, the app looks for the mixer by itself. "Virtual" means it did not find one.

### 8. Use it alongside X AIR Edit

Under **Auto-switch window** at the lower left, choose which window comes to the front when you touch the controller.

- **This app:** the fader view of this app. This is the default.
- **X-AIR Edit:** the X AIR Edit window you already have open.

<img src="docs/images/en/step8-xair.png" width="820" alt="Choosing X-AIR Edit under Auto-switch window">

> Please try it at a rehearsal before you use it in a show. During a show, USB is the safer connection.

## Button layout

<img src="docs/images/en/buttons.png" width="820" alt="SMC-Mixer button layout">

| SMC-Mixer | What it does |
|---|---|
| Faders 1-5 | Channel level. Click a **Bank** box at the top of the app to switch between channels 1-5, 6-10, 11-15 and 16 |
| Faders 6 · 7 · 8 | Always AUX · FX1 (reverb) · main level |
| Knobs 1-5 | Channel gain |
| Knobs 6 · 7 · 8 | AUX gain · FX1 level · main level |
| M · S | Mute · solo (strip 8 has no solo) |
| R | Reverb on or off for that channel. On strip 8, all reverb |
| Square buttons 1-7 | Set the level to 0 dB |
| ◀ ▶ | Change slides (PowerPoint, Canva, browser, and Keynote on a Mac) |
| ▲ ▼ | Computer volume |
| Transport buttons | Run music cues: [GoPause](https://github.com/issuuta/gopause) or MultiPlay on Windows, QLab or GoPause on a Mac. Turn on **Cue app link** first |

**A blinking light under a knob** means the fader is not where the actual level is. Move it through the actual level and it takes over from there, so the sound never jumps.

## If something doesn't work

- **The mixer shows "Virtual":** check that the PC and the mixer are on the same Wi-Fi or cable network. If it still fails, find the mixer's IP in X AIR Edit under Setup and type it into **X18 IP**.
- **You missed the network question:** search Windows Settings for "Allow an app through firewall" and turn this app on.
- **The mixer is not found on a Mac:** check that this app is on in System Settings > Privacy & Security > **Local Network**. If it is on and still fails, type the mixer's IP yourself.
- **"Passcode" is shown on a Mac:** type the 4-digit code from QLab's Workspace Settings > Network > OSC Access into **QLab passcode**. It is not saved, so enter it each time you open the app.
- **Bluetooth won't connect:** disconnect the SMC-Mixer from phones and other devices, switch it off and on, and try again.
- **X AIR Edit doesn't come to the front:** open X AIR Edit first, and check that Auto-switch window is on.

Please report problems under **Issues** at the top of this page. It helps if you include the lines from the app's activity log.

## Good to know

- The app runs in **English and Korean**. It starts in Korean if your computer's language is Korean, and in English otherwise. Click **한 · EN** at the top left to change it. The app remembers your choice. You can't switch while the link is running.
- When a new version is out, one line appears at the top left as you open the app. It downloads only when you press **Get it** and never updates itself. The app also opens normally without internet.
- The mixer I have used it with is the **XR18**. The X18 speaks the same protocol, but I have not tried one. XR16, XR12 and X32 are untested.
- Windows 1.9.0 adds the English screens. The mixing part is the same as in the version before. I have not yet checked this exact file with a real mixer and controller.
- The MultiPlay link has not been tested with MultiPlay itself. In MultiPlay, turn on port 8000 under OSC Control.
- **What was tested on the Mac beta:** opening the app on GitHub's virtual Macs (Apple silicon with macOS 15 and 26, Intel with macOS 15), and faders and buttons with a simulated mixer and a simulated QLab. With the GoPause Mac beta, play, pause, stop and cue selection worked.
- **Not tested yet on the Mac beta:** a physical Mac, a real XR18 or X18, a real SMC-Mixer (USB, Bluetooth, battery), the real QLab and X AIR Edit. Finding the mixer automatically could not be confirmed all the way on a Mac either, so type the mixer's IP if it is not found.

---

## For developers

- **How it works:** SMC-Mixer (Mackie Control MIDI over USB or BLE-MIDI) → this app → X AIR mixer (OSC, UDP 10024)
- **Source:** [`win/`](win/) for Windows, [`mac/`](mac/) for the Mac
- **Build it yourself:** install Python 3.11 on Windows and run `win/build-win.bat`. On a Mac, install Python 3.12 from python.org and run `mac/build-mac.sh`.
- **Libraries:** mido, python-rtmidi, python-osc, bleak, and PyObjC on the Mac. Full notices are in [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt).

Made together with Claude.

## License

[MIT](LICENSE) © 2026 issuuta. Use it, change it and share it freely. It comes without any warranty.

This is a personal project. It is not affiliated with or endorsed by Behringer, M-VAVE or any other company named here, and all names are trademarks of their owners.

<div align="center">

[한국어](README.md) · **English**

<img src="assets/GoMix.png" width="88" alt="App icon">

# GoMix

**A free app for Windows, with a Mac beta, that puts a digital mixer on the real faders of your MIDI controller**

Behringer XR18, X18, X32 and WING, Midas MR18, Allen & Heath Qu, SQ and CQ. Register controllers by touching them, and use several together.

Previously called Issuuta Mixer, and before that XR18 Wireless Mixer Controller (SMC-X18 Bridge).

<a href="https://github.com/issuuta/smc-x18-bridge/releases/latest/download/GoMix-WIN-v3.1.4.zip"><img src="docs/images/en/download-button.png" width="480" alt="Download for Windows v3.1.4"></a>

<a href="https://github.com/issuuta/smc-x18-bridge/releases/latest/download/GoMix-MAC-v3.1.4.zip"><img src="docs/images/mac/en/download-button.png" width="480" alt="Download Mac beta v3.1.4"></a>

The Mac version is a **beta**. It has only been tested on virtual Macs, not yet with a real mixer or controller.

**Apart from the XR18, no mixer has been checked on real hardware.** See [Choosing a mixer](#choosing-a-mixer).

### Picture guides (PDF): [Windows](docs/GoMix-MANUAL-EN-v3.1.4.pdf) · [Mac beta](docs/GoMix-MAC-MANUAL-EN-v3.1.4.pdf)

**This app runs on a computer.** If you are reading this on a phone, send the link to your computer and open it there.

<img src="docs/images/en/main.png" width="900" alt="The app window: connection settings on the left, channel faders on the right">

</div>

## What you need

1. **A Windows 10 or 11 PC**, or **a Mac** (beta, Apple silicon and Intel, opened on macOS 15 and 26)
2. A digital mixer: **Behringer XR18, X18, X32 or WING**, **Midas MR18**, or **Allen & Heath Qu, SQ or CQ** ([what works](#choosing-a-mixer))
3. A MIDI controller with faders. The steps below use an **M-VAVE SMC-Mixer** (8 faders, 8 knobs, Bluetooth and USB). Any other controller can be [registered](#registering-another-controller).
   [See it on AliExpress](https://www.aliexpress.com/item/1005007476672663.html) · I paid somewhere in the 30,000 won range in Korea, and the price changes often. This is not an ad or an affiliate link.
4. The mixer editor, free from the maker: **X AIR Edit** for the XR18 and X18 ([Behringer's page](https://www.behringer.com/en/products/0605-AAD?tab=downloads)), Midas M-AIR Edit for the MR18, or X32-Edit for the X32. For other mixers, use the maker's own app

No mixer or controller yet? You can still open the app and look around.

## Step by step

**On a Mac**, follow [First start on a Mac](#first-start-on-a-mac) instead of steps 1 to 4, then continue from step 5.

### 1. Download

Click the green **Download for Windows** button at the top. If your browser says the file is not commonly downloaded, choose **Keep**.

<img src="docs/images/en/step1-download.png" width="820" alt="1. Click the download button, 2. Open Downloads">

### 2. Unzip and open

Right-click the ZIP file and choose **Extract All**. In the new folder, double-click **GoMix(WIN) v3.1.4.exe**. There is nothing to install.

<img src="docs/images/en/step2-unzip.png" width="820" alt="1. Right-click and extract, 2. Double-click the app">

### 3. Get past the Windows warning (first time only)

If a blue "Windows protected your PC" window appears, click **More info**, then **Run anyway**.

<img src="docs/images/en/step3-warning.png" width="820" alt="1. Click More info, 2. Click Run anyway">

> **Why the warning?** This is a free app made by one person, and it is not signed with a paid developer certificate, so Windows cannot tell who made it. All of the source code is on this page. Only open a copy you downloaded from here, and if you are not comfortable with it, you don't have to open it.

### 4. Allow network access

If Windows asks about network access, click **Allow**. The app needs it to find the mixer.

<img src="docs/images/en/step4-firewall.png" width="820" alt="Allowing network access">

### First start on a Mac

1. Click **Download Mac beta**, double-click `GoMix-MAC-v3.1.4.zip` to unpack it, and move the app to **Applications** in the Finder.

<img src="docs/images/mac/en/step1-install.png" width="820" alt="1. Double-click the ZIP, 2. Move the app to Applications">

2. Open the app once from Applications and click **Done** in the warning. Do not click **Move to Trash**.
3. Open **System Settings > Privacy & Security**, scroll down and click **Open Anyway**. The button is there for about an hour after you try to open the app.
4. In the next window, click **Open Anyway** (or **Open**) and enter your Mac login password.

<img src="docs/images/mac/en/step2-open.png" width="820" alt="1. Click Done, 2. Open Anyway in Settings">

After that, a double-click is enough. These are the steps in [Apple's own guide](https://support.apple.com/en-us/102445). You do not need to turn off any Mac security feature.

5. Allow what macOS asks for. **Local Network** is needed to find the mixer. **Bluetooth** is for the wireless connection and the battery level. To change slides or control GoPause, turn this app on in **System Settings > Privacy & Security > Accessibility**.

<img src="docs/images/mac/en/main.png" width="820" alt="The app on a Mac, connected to a simulated mixer">

### 5. Install the mixer editor

For an XR18 or X18, follow these steps. For an MR18 or X32, get that mixer's editor from the maker's official page.

1. Open [Downloads on Behringer's XR18 page](https://www.behringer.com/en/products/0605-AAD?tab=downloads).
2. Download **X AIR Edit** for **Windows** (on a Mac, for **macOS**), unzip it and open it.

A web search turns up many unofficial sites. **Please download it only from behringer.com.**

This app talks to the mixer directly. The mixer editor is there for when you want to see the whole mixer and make detailed changes.

### 6. Connect to the mixer

The computer and the mixer need to be on the same network.

<img src="docs/images/en/step5-connect.png" width="820" alt="The SMC-Mixer connects to the PC by USB or Bluetooth, and the PC connects to the mixer by Wi-Fi or network cable">

No router? An XR18 or MR18 has its own Wi-Fi you can join. Unless you set a password on it, it connects right away. The X32 has no Wi-Fi of its own, so connect it to your router with a network cable.

<img src="docs/images/en/step6-wifi.png" width="820" alt="1. Set the REMOTE switch to ACCESS POINT, 2. Pick the mixer in the Wi-Fi list">

### 7. Connect the controller and start

1. Switch on the SMC-Mixer and plug it into the PC with a **USB cable**. For Bluetooth, leave it with the BT light blinking.
2. In the app, choose SMC-Mixer or Bluetooth next to **Controller**. The list is refreshed each time you open it.
3. Leave **Mixer** on **Auto**. For any mixer other than an XR18, X18, MR18 or X32, press **Choose**, pick it and type its IP.
4. Press **Start link**. When **Mixer** at the top shows "Online", you are ready.

<img src="docs/images/en/step7-start.png" width="820" alt="Choosing the controller and pressing Start link, then the connected screen">

On the XR18's own Wi-Fi, leave Mixer IP at `192.168.1.1`. On any other network, the app looks for the mixer by itself. "Virtual" means it did not find one.

### 8. Use it alongside the mixer editor

Tick **Show when used** in a section on the left to see the window of whatever you touch: the fader view for Devices, your cue app for Cue app, and the slides for Presentation. Under Devices, choose which window to see. If you don't want ◀ ▶ to change slides, turn off the toggle in the Presentation title bar.

- **GoMix:** the fader view of this app. This is the default.
- **Mixer app:** the X AIR Edit, M-AIR Edit or X32-Edit window you already have open.

<img src="docs/images/en/step8-xair.png" width="820" alt="Choosing Mixer app under Show when used">

> Please try it at a rehearsal before you use it in a show. During a show, USB is the safer connection.

## Button layout

<img src="docs/images/en/buttons.png" width="820" alt="SMC-Mixer button layout">

| SMC-Mixer | What it does |
|---|---|
| Faders 1-5 | Channel level. Click a **Bank** box at the top of the app to switch between channels 1-5, 6-10, 11-15 and 16. Mixers with more channels have more banks |
| Faders 6 · 7 · 8 | Always AUX · FX1 (reverb) · main level |
| Knobs 1-5 | Channel gain |
| Knobs 6 · 7 · 8 | AUX gain · FX1 level · main level |
| M · S | Mute · solo (strip 8 has no solo) |
| R | Reverb on or off for that channel. On strip 8, all reverb |
| Square buttons 1-7 | Set the level to 0 dB |
| ◀ ▶ | Change slides (PowerPoint, Canva, browser, and Keynote on a Mac) |
| ▲ ▼ | Computer volume |
| Transport buttons | Run music cues: [GoPause](https://github.com/issuuta/gopause) or MultiPlay on Windows, QLab or GoPause on a Mac. Turn on the toggle in **Cue app** first |

**A blinking light under a knob** means the fader is not where the actual level is. Move it through the actual level and it takes over from there, so the sound never jumps.

## Registering another controller

Press **Register** next to the controller under **Devices** on the left, then **+ Register a controller**, and pick the MIDI controller you plugged in. Touch the first and the last control when the app asks. It fills in the ones between.

<img src="docs/images/en/controllers.png" width="820" alt="Registering a controller by touching it">

- It asks for **faders, mute, solo, reverb and knobs** in that order. Press **Skip this row** for anything your controller does not have. Single buttons such as bank, play and slide keys are set one by one.
- You can change what each fader does: bank channel, AUX, FX1 or main.
- A registered controller works as soon as you plug it in, and **several can be used together**. The second one starts on the next bank.
- Settings can be exported to a file and loaded on another computer.
- There are ready-made profiles for Mackie-mode controllers, KORG nanoKONTROL2, Behringer X-Touch Compact and Akai APC mini mk2. **Their numbers come from published material and have not been checked on the real devices.** If one does not match, register the controller by touch.

## Choosing a mixer

Press **Choose** next to the mixer under **Devices** to open a window with every mixer the app knows. **Auto** finds whichever of XR18, X18, MR18 or X32 answers. Pick any other mixer here and type its IP, or press **Search the network**.

<img src="docs/images/en/mixers.png" width="820" alt="The mixer window">

| Mixer | Channels | What works | Good to know |
|---|---|---|---|
| Behringer XR18 · X18, Midas MR18 | 16 | Faders, mute, gain, solo, reverb | Only the XR18 has been used for real |
| Behringer X32 | 32 | Faders, mute, gain, solo, reverb | The knob is digital trim on channels without a preamp. The R buttons need a mix bus feeding FX1 |
| Allen & Heath Qu-16 · 24 · 32 · Pac · SB | 16-32 | Faders, mute, gain, solo, reverb | Firmware 1.9 or later. One connection at a time |
| Allen & Heath SQ-5 · 6 · 7 · Rack | 48 | Faders, mute, reverb | The maker's document has no way to control gain or solo |
| Allen & Heath Qu-5 · 6 · 7 | 32 | Faders, mute, reverb | Same as above |
| Allen & Heath CQ-12T · 18T · 20B | 16 | Faders, mute, reverb | Same as above, and one connection at a time |
| Behringer WING · Compact · Rack | 40 | Faders, mute, gain, solo, reverb | The R buttons need a bus with FX1 inserted. Only one app at a time gets live updates |

Functions a mixer does not have are left out of the view. Strip 6 is AUX (ST1 on Qu and CQ, AUX1 on WING, empty on SQ), strip 7 is FX1 and strip 8 is main. DCAs, matrices and EQ are not controlled from this app.

> **Apart from the XR18, none of these mixers has been checked on real hardware.** The links were built from the makers' published protocol documents and tested only with simulated mixers that follow them. Before a show, turn the speakers down and check at a rehearsal that the right channels move.

## If something doesn't work

- **The mixer shows "Virtual":** check that the PC and the mixer are on the same Wi-Fi or cable network. If it still fails, type the mixer's IP into **Mixer IP**. You can find it in X AIR Edit under Setup, or on the X32 itself under SETUP > network.
- **You missed the network question:** search Windows Settings for "Allow an app through firewall" and turn this app on.
- **The mixer is not found on a Mac:** check that this app is on in System Settings > Privacy & Security > **Local Network**. If it is on and still fails, type the mixer's IP yourself.
- **"Passcode" is shown on a Mac:** type the 4-digit code from QLab's Workspace Settings > Network > OSC Access into **QLab passcode**. It is not saved, so enter it each time you open the app.
- **Bluetooth won't connect:** disconnect the SMC-Mixer from phones and other devices, switch it off and on, and try again.
- **The mixer editor doesn't come to the front:** open it first, and check that **Show when used** is ticked under Devices and **Mixer app** is picked.

Please report problems under **Issues** at the top of this page. It helps if you include the lines from the app's activity log.

## Good to know

- The app runs in **English and Korean**. It starts in Korean if your computer's language is Korean, and in English otherwise. Click **한 · EN** at the top left to change it. The app remembers your choice. You can't switch while the link is running.
- When a new version is out, one line appears at the top left as you open the app. It downloads only when you press **Get it** and never updates itself. The app also opens normally without internet.
- The mixer I have used it with is the **XR18**. The X18 and MR18 speak the same protocol, but I have not tried one, and I have not tried a real X32 either. XR16, XR12, MR12 and M32 are untested.
- Changes made on the mixer itself or in another app also show up in the view, on the controller's lights and on motor faders. This has only been checked with simulated mixers.
- The 3.1.4 files have not been checked again with real hardware, the XR18 and SMC-Mixer included.
- Your settings from Issuuta Mixer 2.0.0 and earlier carry over. The release also holds copies under the old names (XR18-MIDI-MIXER…) so that older versions still notice the update. Their contents are the same.
- The MultiPlay link has not been tested with MultiPlay itself. In MultiPlay, turn on port 8000 under OSC Control.
- **What was tested on the Mac beta:** opening the app on GitHub's virtual Macs (Apple silicon with macOS 15 and 26, Intel with macOS 15), and faders and buttons with a simulated mixer and a simulated QLab. With the GoPause Mac beta, play, pause, stop and cue selection worked.
- **Not tested yet on the Mac beta:** a physical Mac, a real mixer, a real controller (USB, Bluetooth, battery), the real QLab and the mixer editors. Finding the mixer automatically could not be confirmed all the way on a Mac either, so type the mixer's IP if it is not found.

---

## For developers

- **How it works:** MIDI controller (USB, plus BLE-MIDI for the SMC-Mixer) → this app → X AIR or M AIR (OSC, UDP 10024), X32 (OSC, UDP 10023), WING (OSC, UDP 2223), Qu, SQ or CQ (MIDI, TCP 51325)
- **Source:** [`core/`](core/) holds the shared part (mixer links, controller profiles, the new windows), [`win/`](win/) is Windows, [`mac/`](mac/) is the Mac. To add a mixer, add one link and one card to `core/gomix_mixers.py`.
- **Build it yourself:** install Python 3.11 on Windows and run `win/build-win.bat`. On a Mac, install Python 3.12 from python.org and run `mac/build-mac.sh`.
- **Libraries:** mido, python-rtmidi, python-osc, bleak, and PyObjC on the Mac. Full notices are in [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt).

Made together with Claude.

## License

[MIT](LICENSE) © 2026 issuuta. Use it, change it and share it freely. It comes without any warranty.

This is a personal project. It is not affiliated with or endorsed by Behringer, Midas, Allen & Heath, M-VAVE or any other company named here, and all names are trademarks of their owners.

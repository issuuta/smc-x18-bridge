<div align="center">

[한국어](README.md) · **English**

<img src="assets/SMC-X18.png" width="88" alt="App icon">

# Issuuta Mixer

**A free app for Windows, with a Mac beta, that lets you mix a Behringer XR18, X18 or X32 or a Midas MR18 with real faders, using a low-cost controller**

Previously called XR18 Wireless Mixer Controller (SMC-X18 Bridge).

<a href="https://github.com/issuuta/smc-x18-bridge/releases/latest/download/ISSUUTA-MIXER-WIN-v2.0.0.zip"><img src="docs/images/en/download-button.png" width="480" alt="Download for Windows v2.0.0"></a>

<a href="https://github.com/issuuta/smc-x18-bridge/releases/latest/download/ISSUUTA-MIXER-MAC-v2.0.0.zip"><img src="docs/images/mac/en/download-button.png" width="480" alt="Download Mac beta v2.0.0"></a>

The Mac version is a **beta**. It has only been tested on virtual Macs, not yet with a real mixer or controller.

**The MR18 and X32 have not been checked on real hardware.** See [Using an MR18 or X32](#using-an-mr18-or-x32).

### Picture guides (PDF): [Windows](docs/ISSUUTA-MIXER-MANUAL-EN-v2.0.0.pdf) · [Mac beta](docs/ISSUUTA-MIXER-MAC-MANUAL-EN-v2.0.0.pdf)

**This app runs on a computer.** If you are reading this on a phone, send the link to your computer and open it there.

<img src="docs/images/en/main.png" width="900" alt="The app window: connection settings on the left, channel faders on the right">

</div>

## What you need

1. **A Windows 10 or 11 PC**, or **a Mac** (beta, Apple silicon and Intel, opened on macOS 15 and 26)
2. A digital mixer: **Behringer XR18, X18 or X32**, or **Midas MR18**
3. **An M-VAVE SMC-Mixer** controller (8 faders, 8 knobs, Bluetooth and USB)
   [See it on AliExpress](https://www.aliexpress.com/item/1005007476672663.html) · I paid somewhere in the 30,000 won range in Korea, and the price changes often. This is not an ad or an affiliate link.
4. The mixer editor, free from the maker: **X AIR Edit** for the XR18 and X18 ([Behringer's page](https://www.behringer.com/en/products/0605-AAD?tab=downloads)), Midas M-AIR Edit for the MR18, or X32-Edit for the X32

No mixer or controller yet? You can still open the app and look around.

## Step by step

**On a Mac**, follow [First start on a Mac](#first-start-on-a-mac) instead of steps 1 to 4, then continue from step 5.

### 1. Download

Click the green **Download for Windows** button at the top. If your browser says the file is not commonly downloaded, choose **Keep**.

<img src="docs/images/en/step1-download.png" width="820" alt="1. Click the download button, 2. Open Downloads">

### 2. Unzip and open

Right-click the ZIP file and choose **Extract All**. In the new folder, double-click **ISSUUTA-MIXER(WIN) v2.0.0.exe**. There is nothing to install.

<img src="docs/images/en/step2-unzip.png" width="820" alt="1. Right-click and extract, 2. Double-click the app">

### 3. Get past the Windows warning (first time only)

If a blue "Windows protected your PC" window appears, click **More info**, then **Run anyway**.

<img src="docs/images/en/step3-warning.png" width="820" alt="1. Click More info, 2. Click Run anyway">

> **Why the warning?** This is a free app made by one person, and it is not signed with a paid developer certificate, so Windows cannot tell who made it. All of the source code is on this page. Only open a copy you downloaded from here, and if you are not comfortable with it, you don't have to open it.

### 4. Allow network access

If Windows asks about network access, click **Allow**. The app needs it to find the mixer.

<img src="docs/images/en/step4-firewall.png" width="820" alt="Allowing network access">

### First start on a Mac

1. Click **Download Mac beta**, double-click `ISSUUTA-MIXER-MAC-v2.0.0.zip` to unpack it, and move the app to **Applications** in the Finder.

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
2. In the app, choose SMC-Mixer or Bluetooth next to **Controller**. If it is not in the list, press ↻.
3. Leave **Mixer** on **Auto**. If the mixer is not found, pick the kind you have.
4. Press **Start link**. When **Mixer** at the top shows "Online", you are ready.

<img src="docs/images/en/step7-start.png" width="820" alt="Choosing the controller and pressing Start link, then the connected screen">

On the XR18's own Wi-Fi, leave Mixer IP at `192.168.1.1`. On any other network, the app looks for the mixer by itself. "Virtual" means it did not find one.

### 8. Use it alongside the mixer editor

Under **Auto-switch window** at the lower left, choose which window comes to the front when you touch the controller.

- **This app:** the fader view of this app. This is the default.
- **Mixer editor:** the X AIR Edit, M-AIR Edit or X32-Edit window you already have open.

<img src="docs/images/en/step8-xair.png" width="820" alt="Choosing Mixer editor under Auto-switch window">

> Please try it at a rehearsal before you use it in a show. During a show, USB is the safer connection.

## Button layout

<img src="docs/images/en/buttons.png" width="820" alt="SMC-Mixer button layout">

| SMC-Mixer | What it does |
|---|---|
| Faders 1-5 | Channel level. Click a **Bank** box at the top of the app to switch between channels 1-5, 6-10, 11-15 and 16. An X32 has 7 banks |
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

## Using an MR18 or X32

Leave **Mixer** on **Auto**. The app finds the mixer and works out which kind it is. If both kinds are on the network it picks the XR18 or MR18 first, so press **X32** to use the X32. Change this while the link is stopped.

| Feature | XR18 · X18 · MR18 | X32 |
|---|---|---|
| Channel faders 1-5 | 16 channels in 4 banks | 32 channels in 7 banks (1-5, 6-10 … 26-30, 31-32) |
| Channel gain | Preamp gain | Gain of the preamp feeding that channel, or digital trim if it has none |
| Strip 6, AUX | Aux input | AUX IN 1 and 2 together. The knob is trim |
| Strip 7, FX1 | FX1 return | FX RTN 1 and 2 together |
| Strip 8, main | Main LR | Main LR |
| Mute · solo · 0 dB | Yes | Yes |
| R (reverb) | Send to FX1 | Send to the mix bus that feeds FX1, bus 13 by default. If no bus feeds FX1, it does nothing and the activity log says so |

With an X32 the app shows 16 channels at a time and follows the bank you pick. DCAs, buses, matrices and EQ are not controlled from this app.

<img src="docs/images/en/x32.png" width="820" alt="The fader view with an X32: bank 4 of 7 is active">

> **This has not been checked on a real MR18 or X32 yet.** It was built from published protocol documents and tested only with a simulated mixer. Before a show, turn the speakers down and check at a rehearsal that the right channels move.

## If something doesn't work

- **The mixer shows "Virtual":** check that the PC and the mixer are on the same Wi-Fi or cable network. If it still fails, type the mixer's IP into **Mixer IP**. You can find it in X AIR Edit under Setup, or on the X32 itself under SETUP > network.
- **You missed the network question:** search Windows Settings for "Allow an app through firewall" and turn this app on.
- **The mixer is not found on a Mac:** check that this app is on in System Settings > Privacy & Security > **Local Network**. If it is on and still fails, type the mixer's IP yourself.
- **"Passcode" is shown on a Mac:** type the 4-digit code from QLab's Workspace Settings > Network > OSC Access into **QLab passcode**. It is not saved, so enter it each time you open the app.
- **Bluetooth won't connect:** disconnect the SMC-Mixer from phones and other devices, switch it off and on, and try again.
- **The mixer editor doesn't come to the front:** open it first, and check that Auto-switch window is on.

Please report problems under **Issues** at the top of this page. It helps if you include the lines from the app's activity log.

## Good to know

- The app runs in **English and Korean**. It starts in Korean if your computer's language is Korean, and in English otherwise. Click **한 · EN** at the top left to change it. The app remembers your choice. You can't switch while the link is running.
- When a new version is out, one line appears at the top left as you open the app. It downloads only when you press **Get it** and never updates itself. The app also opens normally without internet.
- The mixer I have used it with is the **XR18**. The X18 and MR18 speak the same protocol, but I have not tried one, and I have not tried a real X32 either. XR16, XR12, MR12 and M32 are untested.
- The app **reads the mixer when the link starts**. Changes made later on the mixer itself or in another app do not show up here right away. Stop and start the link to refresh the view.
- The 2.0.0 files have not been checked again with real hardware, the XR18 included.
- Your 1.9.0 settings carry over to 2.0.0. The release also holds copies under the old names (XR18-MIDI-MIXER…) so that older versions still notice the update. Their contents are the same.
- The MultiPlay link has not been tested with MultiPlay itself. In MultiPlay, turn on port 8000 under OSC Control.
- **What was tested on the Mac beta:** opening the app on GitHub's virtual Macs (Apple silicon with macOS 15 and 26, Intel with macOS 15), and faders and buttons with a simulated mixer and a simulated QLab. With the GoPause Mac beta, play, pause, stop and cue selection worked.
- **Not tested yet on the Mac beta:** a physical Mac, a real mixer (XR18, X18, MR18 or X32), a real SMC-Mixer (USB, Bluetooth, battery), the real QLab and the mixer editors. Finding the mixer automatically could not be confirmed all the way on a Mac either, so type the mixer's IP if it is not found.

---

## For developers

- **How it works:** SMC-Mixer (Mackie Control MIDI over USB or BLE-MIDI) → this app → X AIR or M AIR mixer (OSC, UDP 10024) or X32 (OSC, UDP 10023)
- **Source:** [`win/`](win/) for Windows, [`mac/`](mac/) for the Mac
- **Build it yourself:** install Python 3.11 on Windows and run `win/build-win.bat`. On a Mac, install Python 3.12 from python.org and run `mac/build-mac.sh`.
- **Libraries:** mido, python-rtmidi, python-osc, bleak, and PyObjC on the Mac. Full notices are in [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt).

Made together with Claude.

## License

[MIT](LICENSE) © 2026 issuuta. Use it, change it and share it freely. It comes without any warranty.

This is a personal project. It is not affiliated with or endorsed by Behringer, Midas, M-VAVE or any other company named here, and all names are trademarks of their owners.

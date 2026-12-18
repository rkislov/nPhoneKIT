# nPhoneKIT 1.6.8.2 • macOS and ALT Linux port

Experimental partial port of [upstream abc2251](https://github.com/nlckysolutions/nPhoneKIT/tree/abc2251).
Both packages run the modified upstream `main.py` with its Qt window, tabs,
worker pool, console, themes and XML strings. Settings are saved per user
under Application Support on macOS and XDG_CONFIG_HOME (default ~/.config)
on Linux. No root privileges are needed to run the GUI.

## Add-ons

Open **Add-ons → Open folder**, copy [battery_report.py](examples/battery_report.py) or [display.json](examples/display.json)
there, then click **Reload → Apply**. New tabs and report buttons are
loaded without a restart. Python reports use a restricted interpreter for calculations, conditions
and formatting over eight read-only inputs from an authorized device.
JSON add-ons can combine the same inputs into a sequence. See the [manifest guide](ADDONS.md)
and [bundled Device add-on](addons/device.json).

## Scope of this branch

Connect one authorized device with USB debugging enabled for ADB actions.
The port reads firmware information and Wi-Fi status, supports normal reboot
and Samsung Download Mode, sets and resets simulated battery levels and
allows selective removal of Samsung apps for user 0. Uninstallation can
erase app data. IMEI lookup opens a browser for manual entry. Feedback
opens a GitHub form. Recovery links to official Google and Samsung help
and does not unlock or erase devices.

The original modem routines, forced crashes, hidden Wi-Fi test menu,
screen lock and FRP bypasses, MTKClient integration, telemetry and automatic
updates are excluded. The upstream documentation below describes the original
release. This branch has only been tested with simulated ADB responses and
GUI startup checks, without a physical phone.

## macOS (tested on Apple Silicon)

Install Android SDK Platform Tools separately via Android Studio or
`brew install --cask android-platform-tools`. Build with Python 3.14 and
Xcode command line tools.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r packaging/macos/requirements.txt
packaging/macos/build.sh
```

The app in build/mac is ad-hoc signed. The installer in dist targets
/Applications and is unsigned and unnotarized.

## ALT Linux p11 (tested on aarch64)

Install build dependencies as root with
`apt-get install rpm-build rpm-build-python3 desktop-file-utils python3-module-PyQt5`.
Run `packaging/alt/build.sh` as a regular user. The binary and source packages
are written to ~/RPM/RPMS/noarch and ~/RPM/SRPMS. Install as root with
`apt-get install ./nphonekit-1.6.8.2-alt1.noarch.rpm` from the directory
containing the binary RPM. Start with `nphonekit` or the application menu.

## Upstream README for reference

<div align="center" markdown="1">
<h1>nPhoneKIT</h1>
  
<img src="images/nphonekit-screenshot.png" height=700px width=700px>

<u>**Safe, free, open-source.**</u>

[![Built with Python](https://img.shields.io/badge/Built%20with-Python-Purple)](https://python.org)
[![Mastodon](https://img.shields.io/badge/-Mastodon-%232B90D9?logo=mastodon&logoColor=white)](https://mastodon.social/@nlckysolutions)
[![Matrix](https://img.shields.io/badge/Matrix-FFF?logo=matrix&logoColor=000)](https://matrix.to/#/#nphonekit:matrix.org)

---

**Need to programmatically use nPhoneKIT in Python scripts? Use [nPhoneCLI](https://github.com/nlckysolutions/nPhoneCLI).**
</div>

---

# Want to support nPhoneKIT? Simply star the repo for more updates coming soon!

---

## Recommended to read this [latest post](https://nlcky.solutions/?p=35) before using nPhoneKIT, for new and existing users.
## Update: nPhoneKIT 1.6.8 is now released, please report any bugs with this experimental version!

---

> [!IMPORTANT]
> Think of any features, or see an open source unlock you'd like to see implemented? Please open an issue either for any feature requests or bugs!
> Most submitted feature requests + bugs will be fixed/implemented in nPhoneKIT v2.
> Would you like to speed up me releasing updates? Simply fill out the form (you will be shown a link to it after an unlock if Contribution Suggestions is enabled.) ***after*** using nPhoneKIT!

---

### Thank You to our Contributors! ❤️

+ @lggcs
+ @Radulepy
+ @TimelessFez
+ Erkan
+ Connor
+ Sino975
+ DMZP
+ Henintsoa
+ mahfoudh
+ lhteufel
+ sassysky
+ creabilly
+ @thistleclaw
+ rakarakija
+ @dim_studios
+ taladrorodri
+ ahmedirfanta41
+ Amon
+ Sheepy

---

# About the project

**nPhoneKIT** is a fully open-source, community-powered toolbox for Android devices, replacing certain closed-source tools that *hide* what they’re doing to your phone.

Unlike some other tools, that are obfuscated and flagged by antivirus scanners, **nPhoneKIT** is:

- ✅ 100% open Python code
- ✅ Actually shows you the commands
- ✅ Does most of the things that other tools can do anyway

### Why choose a tool that *won’t* tell you what it’s doing?
With **nPhoneKIT**, there’s no "magic click" – just real commands and real transparency. More features coming soon 👀

---

### Bugs (as of v1.6.8)
- Motorola FRP not working for most devices.

> [!IMPORTANT]
> If you find a ***new*** bug, **make sure to open a GitHub issue.** This will help me fix the error and make nPhoneKIT better for everyone!

---

### Credits
- **MediaTek features work only using MTKCLIENT, which is in the DEPS folder. Sourced from: https://github.com/bkerler/mtkclient. MTKCLIENT is provided by bkerler and IS NOT owned or created by nPhoneKIT in ANY WAY.**
- **IMEI Checking features work by opening a new tab of www.imei.info in order to check your IMEI yourself.**

---

## Important Information (**READ!**)

- **Motorola FRP Fastboot unlock is EXPERIMENTAL and is not likely to work.**
- nPhoneKIT uses the same unlock methods as many other free tools, but is open-source.
- nPhoneKIT will never ask for a payment nor will it show any ads.
- nPhoneKIT was developed mostly for education by open-sourcing common unlock methods, but is also decently reliable.
- nPhoneKIT is fully FOSS and while it will not ask for a payment, donations are greatly appreciated and your GitHub username can be shown on the README.MD if you would like.
- nPhoneKIT is meant to be used responsibly by proper owners of their own phones.

## Donations
> [!CAUTION]
> Consider donating, even $1? This is a single person project working on my own time to develop this. Any amount is appreciated.
>
> We accept cryptocurrency to help support development:
>
> BTC (Bitcoin): bc1q6996a839k5g4ylh2s3cug403n97s347ld7wlzv
>
> ETH (Ethereum): 0xaaA95Ef59d39DE6A5efEe7631A32daC6293bB0fa
>
> XMR (Monero): 87yMat2XDsvdUnQGJGQdBm8rUAoUpEdh38se1KAR59LyAwdhAZ3bgj5ZMZd8cJRiV3YDZrcBac5b5NzPQLtpKC4jJPmGFGh

## Installation

### Windows 🪟

> [!CAUTION]
> **Please** subscribe to the NlckySolutions YouTube channel to support nPhoneKIT! It's just one click, but helps a ton! If everyone who saw this subscribed, there'd be 10x+ more frequent updates!

> [!TIP]
> Watch easy-to-follow installation video [here!](https://youtu.be/hSK-dW2cTaY) 


<details>
<summary>Classic Install Guide (click here when watching the video)</summary>

  - Download Zadig at https://zadig.akeo.ie/, then install the WinUSB and libusb-win drivers.
- If using a Samsung device, also download and install the Samsung USB drivers at https://developer.samsung.com/android-usb-driver
- Go to the latest release, download Source Code as ZIP.
- Make sure you have Python and Pip installed. You can download both [at the official website](https://www.python.org/downloads/windows). (Note: Make sure to download a version such as Python 3.10, not newer.)
- Extract the zip, open Command Prompt as Administrator, and cd into the source code directory.
- Run the following command:
  ```
  pip install pyserial requests pyqt5 && pip install -r ./deps/mtkclient/requirements.txt
  ```
- Then, (every time you want to run nPhoneKIT you will need to run this in the source folder) (before running the below command, make sure Command Prompt is started as Administrator):
  ```
  python main.py
  ```
</details>

---

### Linux (Debian-based distro) 🐧

> [!CAUTION]
> **Please** subscribe to the NlckySolutions YouTube channel to support nPhoneKIT! It's just one click, but helps a ton! If everyone who saw this subscribed, there'd be 10x+ more frequent updates!

> [!TIP]
> Watch easy-to-follow installation video [here!](https://www.youtube.com/watch?v=lv1ZMkxWEVo) 


<details>
<summary>Classic Install Guide (click here when watching the video)</summary>

- Go to the latest release, download Source Code as ZIP.
- Extract the zip, open Terminal, and cd into the source code directory.
- Run the following command (may differ from the video, that's normal.):
  ```
  sudo apt install python3 python3-tk python3-serial python3-requests python3-pyqt5 python3-distro adb
  ```
- Then, (every time you want to run nPhoneKIT you will need to run this command in the source folder):
  ```
  python3 main.py
  ```

</details>

### Linux (Arch-based distro) 🐧

> [!CAUTION]
> **Please** subscribe to the NlckySolutions YouTube channel to support nPhoneKIT! It's just one click, but helps a ton! If everyone who saw this subscribed, there'd be 10x+ more frequent updates!

> [!TIP]
> Watch easy-to-follow installation video [here!](https://youtu.be/2JWpJUhficA)

<details>
<summary>Classic Install Guide (click here when watching the video)</summary>

- Either download the latest release or clone the repository:

  a. Go to the latest release, download Source Code as ZIP.
    - Then, extract the zip, open Terminal, and cd into the source code directory.
  
  b. or clone the repository directly into a folder using the following command:
    ```
    git clone https://github.com/nlckysolutions/nPhoneKIT.git
    ```
- cd into the source code directory (``cd nPhoneKIT``)
- Run the following command:
  ```
  sudo pacman -Syu python3 tk python-pyserial python-requests pyqt5 android-tools
  ```
- Then, (every time you want to run nPhoneKIT you will need to run this command in the source folder) (make sure to use SUDO):
  ```
  sudo python3 main.py
  ```

</details>

  ## ⚠️ IMPORTANT! If you want MediaTek features on LINUX:
  - In order to enable MTKCLIENT features, please run these additional commands in the source folder which contains main.py.
    ```
    sudo python3 -m venv ./deps/venv
    sudo bash -c 'source ./deps/venv/bin/activate && pip install -r ./deps/mtkclient/requirements.txt'
    ```

    **These commands are REQUIRED on Linux in order to enable ANY MTKCLIENT features. Otherwise, MTKCLIENT simply will not open from nPhoneKIT.**

---

## 📱 Current Features

### Samsung
- FRP Unlock on most U.S. 2024 Samsung Devices 
- FRP Unlock on Aug 2022 - Dec 2022 Security Patch Date Samsung Devices
- FRP Unlock on Pre - Aug 2022 Security Patch Date Samsung Devices
- Get Version/Firmware Info on All Samsung Devices
- Reboot Samsung Devices (Normal or into Download Mode)
- Open Hidden WLANTEST Menu on All Samsung Devices
- IMEI Check Feature
- Remove Bloatware

### Moto
- Experimental FRP unlock
    
### LG
- Legacy Screen Unlock (Pre-G5)

### Mediatek
- MTK Client (by [@bkerler](https://github.com/bkerler/mtkclient))

### Generic Android
- Reboot

---

## Star History

<a href="https://www.star-history.com/?repos=nlckysolutions%2Fnphonekit&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=nlckysolutions/nphonekit&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=nlckysolutions/nphonekit&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=nlckysolutions/nphonekit&type=date&legend=top-left" />
 </picture>
</a>

---

## ⚠️⚠️⚠️ Important Notes

- **nPhoneKIT has a feature called "Success Checks" which will contact external servers, telling them whether a said feature worked on your phone model. No personal data is sent. This helps improve nPhoneKIT. (You may inspect the full success check code if you would like, this is only used to improve and debug. Personal identifiers are anonymized, hashed, and made untraceable)**

---

### ⚖️ Legal

<sub>nPhoneKIT is a tool built entirely from original Python code. It does not include, link to, or distribute any copyrighted firmware, exploits, or proprietary binaries. Any similarity in function to other tools is the result of using standard public command sets (e.g. ADB, AT). This project is not affiliated with or endorsed by Samsung, LG, Google, or other companies. Trademarks used for descriptive purposes only.</sub>

---

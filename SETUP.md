# Laptop Setup Guide — Neuroscience Lab Instruments Crafting Workshop

*Please complete this before Day 1 if at all possible.* Day 1 has a short in-class setup-verification slot, but it assumes most of this is already done — doing it in advance means more hands-on building time for you and less time spent waiting on downloads.

## Before you start

You will need:

- Your own laptop (Mac or Windows), with permission to install software (local administrator/admin rights). If you're bringing a managed work or university laptop that blocks installs, please sort out admin access — or bring a personal laptop instead — before the workshop. We can't fix locked-down permissions during class.
- A stable internet connection (the installs below are roughly 300–500 MB in total).
- About 20–30 minutes.
- Nothing else — the workshop provides the board and a known-good cable for it.

**Please reply and tell us what USB ports your laptop has:** the flat rectangular **USB-A** kind, the small oval **USB-C** kind, or both. Most recent MacBooks are USB-C only. We need this to bring the right cables — the boards use **USB-C**, so a USB-C-only laptop needs a C-to-C cable and a laptop with USB-A ports needs an A-to-C cable. If you'd rather use your own cable, bring one that matches and make sure it's a **data** cable, not a charge-only one.

You do **not** need an ESP32 board to complete Steps 1–3 below — boards are provided at the workshop. Step 4 needs a board and happens on Day 1.

## Step 1 — Install VS Code

VS Code is the only IDE used in this workshop.

**Windows**
1. Go to https://code.visualstudio.com and download the Windows installer.
2. Run it and accept the defaults.

**Mac**
1. Go to https://code.visualstudio.com and download the macOS build matching your chip (Apple menu → About This Mac tells you Apple Silicon vs Intel; if unsure, either build usually still runs, but pick the matching one if offered).
2. Unzip and drag `Visual Studio Code.app` into Applications.
3. Open it once from Applications — macOS may ask you to confirm you trust an app downloaded from the internet.

## Step 2 — Install two VS Code extensions

Open VS Code, click the Extensions icon in the left sidebar (four squares), and install:

1. **Python** — publisher **Microsoft**. Search "Python" and pick the official Microsoft one.
2. **MicroPico** — publisher **paulober**. Search "MicroPico". This is what lets VS Code talk to the ESP32-S3: connect to it, run code on it, and open a live REPL.

Same steps on Windows and Mac.

## Step 3 — Know your board's two USB ports (and the driver, if needed)

The workshop boards (**ESP32-S3 N16R8** dev boards) have **two USB-C ports** side by side. Their names are printed on the **underside** of the board, so you can't see them once the board is pushed into the breadboard:

- **COM** — goes through a small onboard USB-to-serial chip, a **WCH CH343**. **This is the port we use all week.**
- **USB** — the ESP32-S3's own built-in USB. We don't use it in this workshop.

With the chip side facing up and the USB-C ports pointing away from you, **COM is the port on the left** — the same side as the pins labelled **TX** and **RX**. Instructors will also mark the COM port on every kit board.

**Driver:** current Windows (10/11) and macOS versions recognise the CH343 with their built-in drivers, so most of you will have **nothing to install**. Only if no new port appears in Step 4 do you need WCH's driver:

**Windows**
1. Download the **CH343SER** driver from WCH: https://www.wch-ic.com/downloads
2. Run the installer, then restart if prompted.

**Mac**
1. Download the **CH34x / CH343 macOS driver** from the same WCH downloads page and install it.
2. Then go to **System Settings → Privacy & Security** and click **Allow** next to the blocked system-extension notice — macOS blocks new drivers by default until you approve them. Restart if prompted.
3. If you don't see the Allow prompt, restart and check again; it sometimes appears only after a reboot.

The instructors also carry this driver on the offline USB sticks, so you don't need to download it in advance.

## Step 4 — Verify the connection (Day 1, once you have a board)

1. Plug the **COM** port of your ESP32-S3 board into your laptop with a data-capable USB-C cable (the marked port — see Step 3).
2. In VS Code, click the MicroPico icon in the bottom status bar (or open the Command Palette with `Ctrl+Shift+P` / `Cmd+Shift+P` and run "MicroPico: Connect").
3. If you're offered a choice of ports, pick the one that appeared when you plugged the board in (unplug and replug to see which one comes and goes). An instructor will help if you're unsure.
4. MicroPico should detect the board and open a connection. A REPL prompt (`>>>`) should appear in the terminal panel.
5. At the `>>>` prompt, type `print("hello")` and press Enter — you should see `hello` printed back.

If that works, you're fully set up. If not, flag an instructor rather than troubleshooting alone for more than a couple of minutes — it's almost always a one-line fix (cable in the wrong board port, wrong serial port picked, a charge-only cable, or a driver that needs a restart to take effect).

## Quick troubleshooting

- **No port/device shows up at all:** try a different USB cable — many cables, and especially USB-C-to-USB-C ones, are charge-only and carry no data. Ask an instructor for a tested cable rather than trying several of your own.
- **Windows: shows as "Unknown Device" in Device Manager:** install (or reinstall) the CH343SER driver from Step 3 and restart.
- **Mac: nothing happens after installing the WCH driver:** check System Settings → Privacy & Security for a blocked system-extension prompt, click Allow, then restart. This is the most common Mac issue by far.
- **MicroPico connects but the REPL is silent, or the board seems dead:** check the cable is in the board's **COM** port, not the **USB** port. Then disconnect, reconnect, and pick the port that comes and goes when you replug.

## Step 5 — Get the workshop files and open them in VS Code

1. On the repository page, click the green **Code** button → **Download ZIP**, and unzip it. (Or, with git: `git clone https://github.com/ibglab/wired-for-neuroscience.git`.)
2. In VS Code: **File → Open Folder…** and choose the `wired-for-neuroscience` folder.
3. With the board connected, open the Command Palette and run **MicroPico: Configure project** once. This lets MicroPico run files from this folder.
4. Open `day1/d1-03-rgb-blink.py` and click **Run** in the status bar. The board's built-in LED should blink blue. Stop it with **Ctrl+C** or the **Stop** button.

## Optional (needed from Day 2) — Python on the laptop

From Day 2 you'll record and plot data with two small programs that run on your laptop, not on the board. If you have time before the workshop, install Python 3 from https://www.python.org/downloads/ (Windows: tick **"Add python.exe to PATH"**), then in a terminal run:

```
pip install pyserial matplotlib
```

(On a Mac, use `pip3` if `pip` isn't found.) Details are in [`laptop-tools/README.md`](laptop-tools/README.md).

# Laptop tools

These programs run on **your laptop** with ordinary Python 3 — not on the
ESP32. You need them from Day 2 onward to record and plot logs.

| File | What it does |
|------|--------------|
| [`d2-02-capture-laptop.py`](d2-02-capture-laptop.py) | Starts the logging program on the board and saves every CSV row it prints into a file on your laptop |
| [`plot_log.py`](plot_log.py) | Plots any workshop log (one panel per sensor), shows the sampling interval you actually got, and prints a summary |
| [`requirements.txt`](requirements.txt) | The two Python packages these need: `pyserial` and `matplotlib` |

## One-time setup

1. Install Python 3 if you don't have it: https://www.python.org/downloads/
   (Windows: tick **"Add python.exe to PATH"** in the installer.)
2. In a terminal opened in this folder (VS Code: *Terminal → New Terminal*, then
   `cd laptop-tools`):

   ```
   pip install -r requirements.txt
   ```

   On a Mac, use `python3` and `pip3` if `python` / `pip` aren't found.

## Recording live over USB

1. In VS Code, open `day2/d2-02-csv-logging.py` and run
   **MicroPico: Upload current file to board**.
2. Run **MicroPico: Disconnect**. Only one program can use the serial port at a time.
3. List the serial ports:

   ```
   python d2-02-capture-laptop.py
   ```

4. Record, using your port and a descriptive file name:

   ```
   python d2-02-capture-laptop.py COM5 pair07_ldr_lit.csv                    # Windows
   python3 d2-02-capture-laptop.py /dev/cu.wchusbserial1101 pair07_ldr_lit.csv   # Mac
   ```

5. Press **Ctrl+C** to stop. This stops both the recording and the program on
   the board. Keep the cable in and the laptop awake for the whole run.

## Plotting

```
python plot_log.py pair07_ldr_lit.csv
python plot_log.py pair07_ldr_lit.csv --volts     # convert ADC counts to volts (approx.)
python plot_log.py a.csv b.csv                    # several files, one figure each
```

The figure is saved next to the CSV as `<file>.png`. It works on files from the
capture script, on `d2_log.csv` copied off the board, and on the beam-break and
event-detector logs. Text after a `#` on a row is ignored.

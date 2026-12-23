# Respiratory Rate Counter

A small Python project that measures a sleeping dog's respiratory rate (breaths per minute) from a phone video.

**Status:** Working. Tested on two videos of one dog.

## Video rules

The program checks these and gives no reading when they are not met:
- 75 to 95 seconds long. Aim for 85.
- Enough light to see the fur.
- A chest that visibly moves in the video.

The program cannot check these, and breaking them can give a wrong number:
- One dog, asleep or resting on its side.
- Film from the side, at the height of the chest.
- Prop the camera on something steady. Do not hold it.
- Turn the phone sideways.
- Fill most of the picture with the chest.
- Start over if the dog rolls over or gets up.
- No panting. The program is not made for it.

Best settings: 1080p at 30 frames per second. 4K and 60 also work.
The first 15 seconds are skipped so everything can settle. The next 60 are
measured.

## Why I am building this

I am an emergency and ICU veterinary nurse and an electrical and computer engineering student. Breathing rate is one of the first things I check on a patient. Owners of dogs with heart disease are often asked to count sleeping breaths at home, because a rising rate can be an early sign of trouble.

Counting by eye is not hard. It takes time. In the clinic we count for 6 seconds and multiply by 10. That gives a quick average, not a true 60-second count. One breath more or less changes the answer by 10. I want to see how close a video and some signal processing can get to a full 60-second hand count.

My test subject is my German Shepherd, Billie.

## Who it could help

This first version reads one recorded video of a sleeping dog. These are uses I have in mind for later:

- Critical care nurses, through continuous recording with a respiratory alarm. There are often more critical cases than nurses.
- Patients in places where regular monitoring is not allowed, such as an oxygen chamber
- Owners who are blind or have low vision
- Owners counting sleeping breaths at home

## How it works

1. **Read the video.** The program splits the video into individual photos, called frames.
2. **Select the chest.** The user draws a box around the chest on the first frame. Everything outside the box is ignored.
3. **Track the movement.** The program follows patterns in the fur from one frame to the next. Fur moving up means the chest is rising. Fur moving down means it is falling.
4. **Build the waveform.** The small movements are added up to show chest position over time.
5. **Filter the waveform.** A band-pass filter keeps movement between 6 and 120 cycles per minute. Slow drift and fast camera shake are removed.
6. **Count the breaths.** The top of each wave is one breath.
7. **Check the answer.** An FFT tests many breathing speeds against the whole waveform. Both answers have to be within 5 breaths.
8. **Compare with a hand count.** The program plays the same 60 seconds with a timer on screen. The user counts and types in a number before the program shows its own answer.

## No reading beats a wrong reading

The program refuses to give a number it cannot trust. It stops and says what to fix in these cases:

- The video is shorter than 75 seconds or longer than 95 seconds.
- The chest is too dark or blurry to track.
- The chest barely moves. Check the patient first, then the box.
- No single breathing speed clearly stands out.
- The FFT and the count of waveform peaks are more than 5 breaths apart.

A rate under 10 is still shown, with a message to check it by hand.

## How I chose the range

A study of 114 healthy adult dogs found an average sleeping rate of 13 breaths per minute (Rishniw et al., 2012). The lower limit of 6 leaves room for slow breathers. The upper limit of 120 leaves room for fast, shallow breathing without reaching most panting.

## Finding the rate two ways

- **Counting peaks:** each top of the wave is one breath. This is the reported number.
- **FFT:** finds how fast the whole wave repeats. This is the check.

`breathing_rate.py` also has the same check written out as a loop. It scores each breathing speed by multiplying and adding, which is the idea behind the Discrete Fourier Transform (DFT).

## Running it

These steps start from nothing. They work on Mac, Linux and Windows.

### 1. What you need

- Python 3. It was tested on Python 3.12. Check the version with `python3 --version` (Mac/Linux) or `py --version` (Windows).
- Git, to download the code.
- A video of a sleeping dog, about 85 seconds long. See [Video rules](#video-rules).

### 2. Download the code

```
git clone https://github.com/jassgatewood/respiratory-rate-counter.git
cd respiratory-rate-counter
```

### 3. Make a virtual environment

A virtual environment keeps this project's tools separate from the rest of the computer.

Mac or Linux:

```
python3 -m venv .venv
source .venv/bin/activate
```

Windows (Command Prompt or PowerShell):

```
py -m venv .venv
.venv\Scripts\activate
```

`(.venv)` now shows at the start of the line. Run the activate line again each time a new terminal is opened.

If PowerShell says running scripts is disabled, run this once and try again:

```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 4. Install the tools

```
pip install -r requirements.txt
```

### 5. Add a video

Make a `videos` folder and copy the video into it.

Mac or Linux:

```
mkdir videos
cp ~/Downloads/my_dog.mp4 videos/
```

Windows:

```
mkdir videos
copy %USERPROFILE%\Downloads\my_dog.mp4 videos\
```

Change `my_dog.mp4` to the name of the video. Using a file manager to drag it into the folder works too.

### 6. Run it

```
python main.py videos/my_dog.mp4
```

1. A window opens on the first frame. Drag a box over the chest and press Enter.
2. The program follows the fur. A 4K video takes a few minutes.
3. The measured minute plays with a timer. Count each time the chest rises.
4. Type the count and press Enter. The program then shows its own answer.

If a window can't open, for example over SSH or on a computer with no screen, type the box as left, top, width, height in pixels instead:

```
python main.py videos/my_dog.mp4 --box 660,340,420,340
```

To find those numbers, take a screenshot of the video about 15 seconds in and open it in a photo editor that shows pixel positions. Frames wider than 1920 pixels, such as 4K, are halved before the box is used, so halve any numbers measured on one of those. A picture of the box is saved as `results/my_dog/chest_box.png` to check it landed on the chest.

Pictures and videos of each step are saved in `results/` under the video's name. See [What each run saves](#what-each-run-saves).

If the program prints "No reading.", it found something it can't trust. The message says what to fix. See [No reading beats a wrong reading](#no-reading-beats-a-wrong-reading).

## Files

| File | Job |
| --- | --- |
| `main.py` | Runs the whole program |
| `video_reader.py` | Splits the video into frames |
| `chest_selector.py` | Lets the user draw the box |
| `movement_tracker.py` | Tracks the fur and builds the waveform |
| `waveform_filter.py` | Removes jitter and drift |
| `breath_counter.py` | Counts the peaks in the wave and checks them against the FFT |
| `breathing_rate.py` | Checks the count with the FFT |
| `hand_count.py` | Plays the clip with a timer and records the hand count |
| `waveform_plot.py` | Draws the waveform |
| `results_saver.py` | Saves the pictures and videos for each run |
| `videos/` | Holds my videos. Not included on GitHub |

## What each run saves

| File | What it shows |
| --- | --- |
| `chest_box.png` | The first frame with the box drawn on the chest |
| `pixel_change.png` | Two zoomed-in frames with an arrow on fur that moved |
| `waveform.png` | The chest waveform with each breath marked |
| `fft.png` | The strength of each breathing speed tested |
| `count_yourself.mp4` | The measured 60 seconds with a timer and no answer |
| `breath_count.mp4` | The same 60 seconds with the waveform and a rising breath count |

## Tools

- Python
- OpenCV for reading video and tracking movement
- NumPy for the math
- SciPy for the band-pass filter
- Matplotlib for plotting the waveform

## Results

Each video will be compared with a hand count.

| Video | Dog | Hand count | Loop | NumPy FFT | Wave peaks |
| --- | --- | --- | --- | --- | --- |
| Billie 02, asleep | Billie | 29 | 29 | 29 | 29 |
| Billie 01, resting after play | Billie | 56 to 58 | 55 | 55 | 57 |

## Known limits

- The dog has to be asleep and still.
- The box does not follow the dog. Rolling over ends the usable part of the video.
- Panting and dreaming are not handled yet.
- Dark fur in low light may be hard to track.
- Repeat runs can give a very slightly different wave. It has not changed a breath count so far.

## How it was built

I made the design decisions, tested it against my own hand counts and brought the veterinary and signal processing background. Claude helped draft the code.

## Important note

This is a learning project, not a medical device. It should not be used to diagnose or monitor a sick pet. Contact a veterinarian with any concern about a pet's breathing.

## Author

Jass Gatewood, CVT

[jass.gatewood@gmail.com](mailto:jass.gatewood@gmail.com) | [jassgatewood.com](https://jassgatewood.com) | [github.com/jassgatewood](https://github.com/jassgatewood)

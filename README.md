# sCam2webCam

A simple python script to stream an IP security camera directly to a virtual webcam on Windows. It captures the RTSP/HTTP stream and outputs it as a virtual camera device so you can use it in Zoom, Discord, Skype, etc., without needing heavy broadcasting software.

Tested and verified to work with **Hikvision** equipment.

## Installation

1. Install requirements:
pip install -r requirements.txt

2. Run the script:
python main.py

## Virtual Camera Driver

You must have a virtual camera driver installed for the script to output video. The script supports:

1. **UnityCapture** (Recommended): A lightweight standalone driver. You can install it by running `Install.bat` as Administrator from the `drivers/UnityCapture/` folder.
2. **OBS Virtual Camera**: Automatically detected if you already have OBS Studio installed on your system.

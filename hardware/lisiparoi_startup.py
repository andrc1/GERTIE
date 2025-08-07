# lisiparoi_startup.py
import RPi.GPIO as GPIO
import time

LED_PIN = 14  # BCM numbering

# Setup
GPIO.setmode(GPIO.BCM)
GPIO.setup(LED_PIN, GPIO.OUT)

# Turn on LED at full brightness
GPIO.output(LED_PIN, GPIO.HIGH)

# Keep running until interrupted
try:
    while True:
        time.sleep(1)  # prevent CPU overload
except KeyboardInterrupt:
    pass
finally:
    GPIO.cleanup()

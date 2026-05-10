import serial
import time

PORT = "/dev/ttyUSB0"   # Linux: "/dev/ttyUSB0"
BAUD = 9600

def kapi_ac():
    ser = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(2)  # Arduino reset süresi
    ser.write(b"1")
    ser.close()
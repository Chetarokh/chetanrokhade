import time
import serial
import sys
from datetime import datetime

# Redirect print output to a log file
log_file = open("print_output.log", "a")
sys.stdout = log_file

# Settings (customize as needed)
SERIAL_PORT = '/dev/ttyUSB0'  # Replace with COM port if on Windows (e.g., 'COM3')
BAUD_RATE = 115200
TIMEOUT = 2  # seconds
REBOOT_INTERVAL = 150  # seconds between reboots

def log_print(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"{timestamp} - {msg}")

def send_command(ser, command, delay=5):
    try:
        ser.write((command + "\r\n").encode())
        time.sleep(delay)
        output = ser.read(ser.in_waiting).decode(errors="ignore").strip()
        return output
    except Exception as e:
        return f"Error executing command '{command}': {e}"

def ap_connect_serial():
    try:
        with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=TIMEOUT) as ser:
            time.sleep(2)  # wait for prompt
           
            log_print("Connected to AP over serial")

            output = ser.read(ser.in_waiting).decode(errors="ignore").strip()
            log_print(f"Initial output: {output}")

            output = send_command(ser, "fwap --version")
            log_print(f"fwap version: {output}")

            output = send_command(ser, "cat /etc/firewalla_release | grep version")
            log_print(f"Firmware version: {output}")

            output = send_command(ser, "ethtool eth0 | grep Speed")
            log_print(f"Port speed: {output}")

            send_command(ser, "reboot", delay=1)
            log_print("Reboot command sent")

    except serial.SerialException as e:
        log_print(f"Serial connection failed: {e}")
    except Exception as e:
        log_print(f"Unexpected error in ap_connect_serial: {e}")

if __name__ == "__main__":
    try:
        i = 1
        while True:
            log_print("=" * 40)
            log_print(f"Reboot iteration: {i}")
            log_print("=" * 40)
            log_print("Rebooting CiG-224 AP")

            ap_connect_serial()
            log_print(f"Sleeping for {REBOOT_INTERVAL} seconds while AP reboots...\n")
            time.sleep(REBOOT_INTERVAL)

            log_print("Checking if AP is back online...\n")
            i += 1

    except KeyboardInterrupt:
        log_print("Script interrupted by user. Exiting...")
    except Exception as e:
        log_print(f"Fatal error: {e}")
    finally:
        log_file.close()

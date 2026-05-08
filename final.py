import RPi.GPIO as GPIO

from pn532 import *

from lcd_i2c import LCD_I2C

lcd = LCD_I2C(39, 16, 2)

# Turn on the backlight
lcd.backlight.on()

def strip_text(x):
    x = x.translate(str.maketrans("", "", ".][,'"))
    return x

if __name__ == '__main__':
    try:
        #pn532 = PN532_SPI(debug=False, reset=20, cs=4)
        #pn532 = PN532_I2C(debug=False, reset=20, req=16)
        pn532 = PN532_UART(debug=False, reset=20)

        ic, ver, rev, support = pn532.get_firmware_version()
        print('Found PN532 with firmware version: {0}.{1}'.format(ver, rev))

        # Configure PN532 to communicate with MiFare cards
        pn532.SAM_configuration()

        print('Waiting for RFID/NFC card...')
        lastcard = pn532.read_passive_target(timeout=0.5)
        while True:
            # Check if a card is available to read
            uid = pn532.read_passive_target(timeout=0.5)
            print('.', end="")
            # Try again if no card is available.
            if uid is None:
                continue
            if uid == lastcard:
                continue
            lastcard = uid
            print('Found card with UID:', [hex(i) for i in uid])
            card = [hex(i) for i in uid]
            card = str(card)
            with open("cards.txt","a") as f:
                print(card, file=f)
            screen = strip_text(card)
            lcd.clear()
            if len(screen) > 16:
                screen1 = screen[:16] + 24 * " "
                screen2 = screen[16:]
                print(screen1)
                print(screen2)
                lcd.write_text(screen1)
                lcd.write_text(screen2)
            else:
                lcd.write_text(screen)
    except Exception as e:
        print(e)
    finally:
        GPIO.cleanup()


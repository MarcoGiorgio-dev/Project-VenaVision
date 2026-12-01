from gpiozero import LED, PWMLED
from time import sleep

class NIR_led:
    def __init__(self):
        self.nir = PWMLED(18, frequency = 1000)
        self.led = LED(17)

    def on(self):
        self.nir.value = 1
        self.led.on()

    def off(self):
        self.nir.value = 0
        self.led.off()

    def close(self):
        self.nir.close()
        self.led.close()
        print("All LEDs closed.")

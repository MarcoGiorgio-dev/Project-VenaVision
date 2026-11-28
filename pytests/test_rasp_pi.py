import camera
import data_transfer
import main
import nir_led
import stepper_motor
import ultrasound_sensor
import vibration_motor


def test_nir_led_on_and_off(monkeypatch):
    class FakeLED:
        def __init__(self, *args, **kwargs):
            self.value = None
            self.was_closed = False

        def on(self):
            self.value = 1

        def off(self):
            self.value = 0

        def close(self):
            self.was_closed = True

    monkeypatch.setattr(nir_led, "LED", FakeLED)
    monkeypatch.setattr(nir_led, "PWMLED", FakeLED)

    lights = nir_led.NIR_led()
    lights.on()
    assert lights.nir.value == 1
    assert lights.led.value == 1

    lights.off()
    assert lights.nir.value == 0
    assert lights.led.value == 0


def test_ultrasound_sensor(monkeypatch):
    class FakeSensor:
        def __init__(self, **kwargs):
            self.distance = 0.25
            self.closed = False

        def close(self):
            self.closed = True

    monkeypatch.setattr(ultrasound_sensor, "DistanceSensor", FakeSensor)

    sensor = ultrasound_sensor.Distance()
    assert sensor.get_distance() == 0.25

    sensor.close()
    assert sensor.sensor.closed is True


def test_camera(monkeypatch, tmp_path):
    class FakeCamera:
        def create_video_configuration(self, **kwargs):
            return kwargs

        def configure(self, config):
            self.config = config

        def set_controls(self, controls):
            self.controls = controls

        def start(self):
            self.started = True

        def capture_file(self, filename):
            self.filename = filename

        def stop(self):
            self.stopped = True

        def close(self):
            self.closed = True

    monkeypatch.setattr(camera, "Picamera2", FakeCamera)
    monkeypatch.setattr(camera, "sleep", lambda seconds: None)
    monkeypatch.setattr(camera, "PICTURE_DIR", tmp_path)

    cam = camera.Camera()
    cam.start()
    filename = cam.get_frame()

    assert filename.endswith("mr_vein.jpg")
    assert cam.camera.started is True
    assert cam.camera.filename == filename

    cam.stop()
    cam.close()
    assert cam.camera.closed is True


def test_data_transfer(monkeypatch, tmp_path):
    uploaded = {}

    class FakeSFTP:
        def put(self, local_path, remote_path):
            uploaded["temporary_path"] = remote_path

        def posix_rename(self, old_path, new_path):
            uploaded["final_path"] = new_path

        def close(self):
            uploaded["sftp_closed"] = True

    class FakeSSH:
        def load_system_host_keys(self):
            pass

        def connect(self, **kwargs):
            uploaded["connected"] = True

        def open_sftp(self):
            return FakeSFTP()

        def close(self):
            uploaded["ssh_closed"] = True

    monkeypatch.setattr(data_transfer.paramiko, "SSHClient", FakeSSH)

    picture = tmp_path / "test.jpg"
    picture.write_text("test image")

    transfer = data_transfer.DataTransfer(
        "server", "user", None, "/pictures"
    )
    transfer.send_pic(str(picture))

    assert uploaded["connected"] is True
    assert uploaded["temporary_path"] == "/pictures/test.jpg.tmp"
    assert uploaded["final_path"] == "/pictures/test.jpg"
    assert uploaded["sftp_closed"] is True
    assert uploaded["ssh_closed"] is True


def test_stepper_motor(monkeypatch):
    class FakePin:
        def __init__(self, pin):
            self.pin = pin
            self.value = 0

        def off(self):
            self.value = 0

    monkeypatch.setattr(stepper_motor, "OutputDevice", FakePin)
    monkeypatch.setattr(stepper_motor.time, "sleep", lambda seconds: None)

    motor = stepper_motor.Stepper()
    motor.move(1)

    assert [pin.value for pin in motor.pins] == [1, 0, 0, 0]

    motor.close()
    assert [pin.value for pin in motor.pins] == [0, 0, 0, 0]


def test_vibration_motor(monkeypatch):
    class FakeMotor:
        def __init__(self, pin):
            self.pin = pin
            self.blink_settings = None
            self.closed = False

        def blink(self, **kwargs):
            self.blink_settings = kwargs

        def off(self):
            pass

        def close(self):
            self.closed = True

    monkeypatch.setattr(vibration_motor, "DigitalOutputDevice", FakeMotor)

    motor = vibration_motor.VibrationMotor()
    motor.vib()

    assert motor.motor.pin == vibration_motor.VIB_PIN
    assert motor.motor.blink_settings == {
        "on_time": 0.2,
        "off_time": 0.15,
        "n": 2,
        "background": False
    }

    motor.close()
    assert motor.motor.closed is True


def test_main_distance_limit():
    assert main.is_triggered(0.10) is True
    assert main.is_triggered(0.05) is True
    assert main.is_triggered(0.20) is False

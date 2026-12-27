# Device and configuration guide

[Installation and two runnable examples](../README.md) · [Platform demonstration](https://youtu.be/3tm7NqCpE-c)

![CVLab platform from the manuscript](imgs/platform.jpg)

## Choose a client

| Task | Import from cvlab.devices | Methods and behaviour |
| --- | --- | --- |
| Inspect gantry position | Arm | `get_position()` queries the controller. `open_gripper()` and `close_gripper()` actuate the PLC. |
| Move a GRBL axis | RobotClient, Arm, Echem | `send_gcode()`, `home()`, `wait_until_idle()` and `execute_routine(file)` interact with the selected service. |
| Control the electrochemical station | Echem | `raise_electrodes()`, `lower_electrodes()`, `polisher_set_speed()`, `turn_stirrers_on()`, `pipette_arm_send_gcode()` operate distinct mechanisms. |
| Read a probe or camera | PHMeter, ToledoPhMeter, Camera | `read_ph()` uses probe-specific formats. `capture()` returns image bytes. |
| Acquire measurements | PotentiostatClient | `status(id)` returns a device response. `cyclic_voltammetry()`, `linear_voltammetry()`, `open_circuit()` and `electrolysis()` can return CSV bytes. |
| Prepare a sample | SolidDispenser, SyringePump, Mixer, Capper | The dispensing clients take device-specific dictionaries. Check the server's units and valve or cartridge assignment before use. |
| Position and wash | TopCarousel, BottomCarousel, Stirrer, Plc | TCP commands control carousel motors, relays and washing accessories. |

## Configuration and responses

- [config.py](../cvlab/utils/config.py) defines the complete set of required keys. Use the matching checkout of CVLabUIBackend for the profiles in backend/data/conf. Missing, extra or malformed fields can cause `load_config()` to return `None`.
- `conf_dummy.json` targets local simulators. `conf_dummy_fixed_ip.json` is a network simulation profile. `devices_urls.json` targets laboratory hardware. Check the actual destinations in the selected file.
- [base.py](../cvlab/devices/base.py) implements HTTP and newline-terminated TCP communication. HTTP helpers can return `None` on failure. A successful TCP send confirms only that the command was written.
- The robot `status()` wrapper uses cached coordinates. Use `get_position()` for the service's position response. Verify physical state independently if a command times out. Do not automatically repeat movements or dispensing after an uncertain response.
- [potentiostat.py](../cvlab/devices/potentiostat.py) passes instrument IDs directly. The UI backend separately maps P1, P2 and P3 to service IDs 0, 1 and 2.

The example calls in the main README are for a clean simulation environment. Physical routines require the installed geometry, calibration, consumables and supervised commissioning.

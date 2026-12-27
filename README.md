# CVLabCore

CVLabCore is the Python package behind the [CVLab electrochemistry platform](https://github.com/FranciscoMunguiaGaleano/CVLab). Import it as `cvlab` to read robot positions, address laboratory accessories and retrieve instrument data. The same classes work with simulated and physical services. **Your addresses determine which equipment receives commands.**

[![Watch the CVLab robotic platform demonstration on YouTube](https://i.ytimg.com/vi/3tm7NqCpE-c/hqdefault.jpg)](https://youtu.be/3tm7NqCpE-c)

[Watch the demonstration](https://youtu.be/3tm7NqCpE-c) · [Full platform setup](https://github.com/FranciscoMunguiaGaleano/CVLab/blob/main/docs/installation.md) · [Device reference](docs/README.md)

## Install the library

For a standalone CVLabCore checkout, run the following from the directory containing pyproject.toml. Use a Python environment with pip.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -c "from cvlab.devices import Arm, Echem, PotentiostatClient"
```

The import check needs no instruments. Installing the package alone does not start any servers. If you already installed the UI backend requirements from the full platform checkout, that environment already includes an editable CVLabCore installation.

## First example · read two robot positions

For the examples below use the **full CVLab checkout**. It includes this library, the simulator and a matching device configuration. Start in a directory where you want the clone. Skip cloning if you already have it.

```bash
git clone --recurse-submodules https://github.com/FranciscoMunguiaGaleano/CVLab.git
cd CVLab
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e ./CVLabCore
python -m pip install -r CVLabDummyServers/requirements.txt
python CVLabDummyServers/servers/dummy_servers.py
```

Leave the simulator running on an isolated development host. Confirm the arm, electrochemistry robot and potentiostat services started on ports 5000, 5001 and 5015. Stop if another process owns any of those ports.

In a second terminal at the **CVLab root**, run `. .venv/bin/activate` and then `python`. Paste the following into that Python session. No React app, Flask UI backend or API key is needed.

```python
from pathlib import Path
from cvlab.devices import Arm, Echem, PotentiostatClient
from cvlab.utils.config import load_config

profile = Path("CVLabUIBackend/backend/data/conf/conf_dummy.json")
cfg = load_config(str(profile))
if cfg is None:
    raise RuntimeError(f"Check the profile and working directory: {profile.resolve()}")

arm = Arm(name="Gantry", arm_url=cfg.ARM_URL,
          arm_aux_url=cfg.PLC_URL, arm_aux_port=cfg.PLC_PORT)
station = Echem(
    name="Electrochemistry",
    echem_url=cfg.ECHEM_URL,
    echem_aux_url=cfg.ECHEM_AUX_URL, echem_aux_port=cfg.ECHEM_AUX_PORT,
    pipette_url=cfg.PIPETTE_URL,
    pipette_aux_url=cfg.PIPETTE_AUX_URL, pipette_aux_port=cfg.PIPETTE_AUX_PORT,
    plc_url=cfg.PLC_URL, plc_port=cfg.PLC_PORT,
    stirrer_url=cfg.STIRRER_URL, stirrer_port=cfg.STIRRER_PORT,
)
print(arm.get_position())
print(station.get_position())
```

On a freshly started simulator, both replies include `state: Idle` and zero X, Y and Z values under `MPos`. If a call returns `None`, check the service and its console before continuing. These queries do not home or move a robot.

## Second example · retrieve a simulated voltammogram

Continue in the same session. This sends a measurement request. The explicit loopback check keeps the example on the expected dummy service. The unusual spelling of `POTENTIOSTASTS_URL` matches the configuration schema.

```python
import csv
from io import StringIO

if cfg.POTENTIOSTASTS_URL != "http://127.0.0.1:5015":
    raise RuntimeError("This example requires the local dummy potentiostat")

instrument = PotentiostatClient(base_url=cfg.POTENTIOSTASTS_URL)
payload = instrument.cyclic_voltammetry(
    potentiostat_id=1, i_range="5", start_potential=0,
    potential_vertex=1, scan_rate=100, cycles=2, increment=0.01,
)
if not payload:
    raise RuntimeError("No CSV returned. Check the dummy service on port 5015.")

rows = list(csv.DictReader(StringIO(payload.decode("utf-8"))))
print(len(rows), sorted({row["Cycle"] for row in rows}))
print(rows[0])
```

Expect `800 ['1', '2']` followed by a row with Potential, Current and Cycle. The simulator adds noise, so current values vary. The returned bytes remain in memory. A full workflow adds a blank, sample tracking, images and reporting. Exit Python and stop the simulator with Ctrl+C when finished.

## How the library fits into CVLab

![CVLab software architecture from the manuscript](docs/imgs/Software.jpg)

A Python script can address the simulated services directly, as above. The React interface sends requests through Flask. The interactive runner creates its own device clients. The backend environment variable `CVLAB_SIMULATION` does not select a profile for standalone Python code.

See the [device and configuration guide](docs/README.md) before adapting examples to your own setup.

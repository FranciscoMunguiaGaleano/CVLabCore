# CVLab device library

[Platform demonstration](https://youtu.be/3tm7NqCpE-c)

![CVLab platform from the draft manuscript](imgs/platform.jpg)

Install from the CVLabCore root using `python -m pip install -e .`. The pyproject defines the package and dependencies. requirements.txt is provided for dependency-only setup.

## Check a simulated robot

Start CVLabDummyServers and use a Python session from the CVLabCore directory with the sibling UI backend available.

```python
from cvlab.devices import Arm
from cvlab.utils.config import load_config

cfg = load_config("../CVLabUIBackend/backend/data/conf/conf_dummy.json")
if cfg is None:
    raise RuntimeError("Check the simulator profile path")
arm = Arm(name="Simulated arm", arm_url=cfg.ARM_URL,
          arm_aux_url=cfg.PLC_URL, arm_aux_port=cfg.PLC_PORT)
print(arm.get_position())
```

## Communication boundaries

![Software architecture from the draft manuscript](imgs/Software.jpg)

Device provides HTTP and newline-terminated TCP operations. RobotClient adds G-code and motion status requests. The arm, pipette and electrochemical gantry use robot services. Relays, carousels, stirring and pumps use TCP accessories. Potentiostat methods can return CSV bytes. Camera capture returns image bytes.

Inspect method return values before chaining operations. A successful socket write alone cannot confirm movement. The configuration dataclass in cvlab/utils/config.py expects the full device profile. Standalone callers select their own file explicitly.

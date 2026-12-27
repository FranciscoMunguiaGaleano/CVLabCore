"""Select instrument delays once when the device profile is loaded."""

import os
import time


def instrument_wait(simulation=False):
    if simulation is True and os.getenv("CVLAB_SIMULATION_REALTIME") != "1":
        return _skip_delay
    return time.sleep


def _skip_delay(seconds):
    pass

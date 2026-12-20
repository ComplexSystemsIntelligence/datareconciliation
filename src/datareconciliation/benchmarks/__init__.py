"""Benchmark processes with known truth: the running examples of the book."""
from .classics import ammonia_flowsheet, crowe_leak_example, heat_exchanger_bypass, ripps_example
from .cstr import CSTR, simulate_cstr
from .networks import (consistent_flows, make_measurements, recycle_plant, steam_network, teaching_plant,
                       utility_network)
from .polymer import PolymerReactor, simulate_polymer
from .processes import simulate_blending, simulate_positioning

__all__ = ["CSTR", "simulate_cstr", "teaching_plant", "recycle_plant", "steam_network", "utility_network",
           "consistent_flows", "make_measurements", "simulate_blending", "simulate_positioning",
           "PolymerReactor", "simulate_polymer", "heat_exchanger_bypass", "ammonia_flowsheet",
           "ripps_example", "crowe_leak_example"]

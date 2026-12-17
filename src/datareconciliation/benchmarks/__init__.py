"""Simulated benchmark processes with known truth."""
from .cstr import CSTR, simulate_cstr
from .networks import consistent_flows, make_measurements, mixer_splitter, recycle_plant, utility_network
from .processes import simulate_blending, simulate_polymer_grade, simulate_positioning, simulate_spectra

__all__ = ["CSTR", "simulate_cstr", "mixer_splitter", "recycle_plant", "utility_network", "consistent_flows",
           "make_measurements", "simulate_blending", "simulate_polymer_grade", "simulate_spectra",
           "simulate_positioning"]

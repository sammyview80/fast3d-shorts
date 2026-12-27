"""Everything a take needs: from kit import *"""
import os
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"): os.environ.setdefault(_k, "4")
from .geo import *
from .scene import *
from .parts import *
from .people import Person, person

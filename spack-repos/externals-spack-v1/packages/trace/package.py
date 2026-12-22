# Copyright 2013-2020 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)


import os

from spack_repo.builtin.build_systems.cmake import CMakePackage
from spack.package import *

class Trace(CMakePackage):
    """A utility providing extremely fast print statements to memory (as well as stdout/stderr) developed by Ron Rechenmacher"""

    homepage = "https://github.com/art-daq/trace"
    git      = "https://github.com/art-daq/trace.git"

    version('3.24.00', commit='6add133be9b6b1dbdbca92c4d1f8eda7066e6ca8')










    def setup_run_environment(self, env):
        env.prepend_path('PYTHONPATH', self.prefix.python)

        # Next two lines taken from https://github.com/art-daq/artdaq-spack/blob/develop/packages/trace/package.py
        file_to_source = self.prefix.join("bin/trace_functions.sh")  
        print(f'source {file_to_source}')

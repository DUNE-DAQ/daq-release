# Copyright Spack Project Developers. See COPYRIGHT for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.bundle import BundlePackage

from spack.package import *


class Systems(BundlePackage):
    """DUNE DAQ programming languages and compiler toolchain."""

    homepage = "https://dune-daq-sw.readthedocs.io/en/latest/"

    version("UB_DEV_261203_A10")

    depends_on("python@3.12.12 ~ssl")
    depends_on("gcc@14.3.0 +binutils")

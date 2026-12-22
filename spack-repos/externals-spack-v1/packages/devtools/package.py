# Copyright Spack Project Developers. See COPYRIGHT for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.bundle import BundlePackage

from spack.package import *


class Devtools(BundlePackage):
    """DUNE DAQ development tools."""

    homepage = "https://dune-daq-sw.readthedocs.io/en/latest/"

    version("UB_DEV_261203_A10")

    depends_on("systems@UB_DEV_261203_A10")
    depends_on("cmake@4.1.2 +ownlibs")
    depends_on("gdb@16.2 ~python")
    depends_on("ninja@1.10.0")

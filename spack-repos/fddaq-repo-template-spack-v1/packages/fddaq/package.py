# Copyright 2013-2021 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)


from spack_repo.builtin.build_systems.bundle import BundlePackage

from spack.package import *


class Fddaq(BundlePackage):
    """A dummy package meant to pull in all the packages in the DUNE FDDAQ suite"""

    homepage = "https://dune-daq-sw.readthedocs.io/en/latest/"

    version("XRELEASEX")

    variant('build_type', default='RelWithDebInfo',
            description='The build type to build',
            values=('Debug', 'Release', 'RelWithDebInfo'),
            multi=True)

    variant("dev", default=True, description="Include build dependencies for a development environment")

    def setup_run_environment(self, env):
        env.set('DUNE_DAQ_BASE_RELEASE', "XRELEASEX")


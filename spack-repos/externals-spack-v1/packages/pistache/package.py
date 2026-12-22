# Copyright 2013-2020 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)


import glob
import os

from spack_repo.builtin.build_systems.cmake import CMakePackage
from spack.package import *

#class Pistache(MesonPackage):
class Pistache(CMakePackage):
    """An elegant C++ REST framework."""

    homepage = "http://pistache.io"
    url      = "https://github.com/oktal/pistache/archive/v0.0.0.tar.gz"
    git      = "https://github.com/oktal/pistache.git"

    maintainers = ['jcfreeman2']

    # JCF, Oct-23-2021

    # Commit a54a4fab00252a9 dates from Oct-6-2020 on the master
    # branch of pistache, whereas the version in ups is dated
    # Oct-7-2020. Between that and the header files (at the very
    # least) being identical between the ups product and the commit hash's, 
    # it's probably a safe bet that this is the hash we want

    # JCF, Dec-5-2024

    # Commit 6e59eb21b495a7a is just the current head of the master
    # branch; except for an isolated incident in 2022 there are no
    # Pistache tags. The hope is this will build correctly under gcc
    # 13.2, which was not the case with the dunedaq-v2.8.0 version
    # below

    # JCF, Dec-17-2024

    # fddaq-v5.3.0 and dunedaq-v2.8.0 are the same, except fddaq-v5.3.0 builds
    # against gcc 13.2.0 because of a patch and dunedaq-v2.8.0 doesn't

    # JCF, Dec-30-2025

    # fddaq-v5.6.0 is also the same, except there's an additional
    # patch which will support newer versions of CMake (e.g., v4.1.2)

    version('fddaq-v5.6.0', commit="a54a4fab00252a9")
    version('fddaq-v5.3.0', commit="a54a4fab00252a9")
    version('dunedaq-v2.8.0', commit="a54a4fab00252a9")
    version('master', branch='master')

    depends_on('libpthread-stubs')
    depends_on('rapidjson')

    patch('build_under_gcc_13.2.0.patch', sha256='455c25d3b54c2ceabe24c5b564a3ab6b6b3b4585c725b77807e38dd16ffce90e', when='@fddaq-v5.3.0')
    patch('build_under_gcc_13.2.0.patch', sha256='455c25d3b54c2ceabe24c5b564a3ab6b6b3b4585c725b77807e38dd16ffce90e', when='@fddaq-v5.6.0')

    patch("update_cmake_minimum_required.patch", sha256="2dcde02fc983b470ab53d462bcda409eb66549f223c1bc46b5f6e50a4744f55f", when="@fddaq-v5.6.0")
    
    @run_before("cmake")
    def install_dune_cmakelists(self):
        copy(
            join_path(os.path.dirname(__file__), "CMakeLists.txt"),
            join_path(self.stage.source_path, "CMakeLists.txt"),
        )

    @run_after("install")
    def install_dune_cmake_metadata(self):
        lib64 = self.prefix.lib64
        os.makedirs(str(lib64), exist_ok=True)
        for library in glob.glob(os.path.join(self.build_directory, "src", "*.so*")):
            copy(library, lib64)

        for name in (
            "PistacheConfig.cmake",
            "PistacheConfigVersion.cmake",
            "PistacheTargets.cmake",
            "PistacheTargets-release.cmake",
        ):
            copy(join_path(os.path.dirname(__file__), name), self.prefix)

# Copyright Spack Project Developers. See COPYRIGHT for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class Libtorrent(CMakePackage):
    """The DUNE DAQ libtorrent-rasterbar package."""

    homepage = "https://github.com/arvidn/libtorrent"
    git = "https://github.com/arvidn/libtorrent.git"

    version("2.0.9", commit="4d0b6c7433f8aa42cfcc54f7923adca1d0015f72", submodules=True)

    depends_on("cmake", type="build")
    depends_on("boost")

    def cmake_args(self):
        return [self.define("CMAKE_CXX_STANDARD", "17")]

    def setup_build_environment(self, env):
        env.prepend_path("LIBRARY_PATH", "/usr/lib64")
        env.prune_duplicate_paths("LIBRARY_PATH")

    def setup_run_environment(self, env):
        env.prepend_path("LIBRARY_PATH", "/usr/lib64")
        env.prune_duplicate_paths("LIBRARY_PATH")

    def setup_dependent_build_environment(self, env, dependent_spec):
        env.prepend_path("LIBRARY_PATH", "/usr/lib64")
        env.prune_duplicate_paths("LIBRARY_PATH")

    def setup_dependent_run_environment(self, env, dependent_spec):
        env.prepend_path("LIBRARY_PATH", "/usr/lib64")
        env.prune_duplicate_paths("LIBRARY_PATH")

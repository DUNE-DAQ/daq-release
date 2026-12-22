# Copyright 2013-2019 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import os

from spack_repo.builtin.build_systems.cmake import CMakePackage
from spack.package import *

def sanitize_environments(*args):
    for env in args:
        for var in ('PATH', 'CET_PLUGIN_PATH',
                    'LD_LIBRARY_PATH', 'DYLD_LIBRARY_PATH', 'LIBRARY_PATH',
                    'CMAKE_INSTALL_RPATH', 'CMAKE_PREFIX_PATH', 'ROOT_INCLUDE_PATH'):
            env.prune_duplicate_paths(var)
            env.deprioritize_system_paths(var)


class Cetlib(CMakePackage):
    """A utility library for the art suite."""

    homepage = 'https://github.com/art-framework-suite/cetlib'
    git_base = 'https://github.com/art-framework-suite/cetlib.git'
    url = 'https://github.com/art-framework-suite/cetlib/archive/refs/tags/v3_13_04.tar.gz'

    version('3.18.01', tag='v3_18_01', git=git_base, get_full_repo=True)

    variant('lite', default=False, description="Remove a number of dependenciesnot needed starting with version 3.18.01")

    patch('cetlib_lite.patch', when='@3.18.01:')

    variant('cxxstd',
            default='17',
            values=('14', '17'),
            multi=False,
            description='Use the specified C++ standard when building.')

    depends_on('cmake@3.23.1~ownlibs', type='build')
    depends_on('cetmodules', type='build')
    depends_on('catch2', type=('build', 'link'))
    depends_on('intel-tbb', when='~lite', type=('build', 'link'))
    depends_on('sqlite', when='~lite', type=('build', 'link'))
    depends_on('openssl', when='~lite')
    depends_on('perl', when='~lite')  # Module skeletons, etc.  

    for build_type in ["Debug", "Release", "RelWithDebInfo"]:
        depends_on(f'cetlib-except build_type={build_type}', when=f'build_type={build_type}')

        depends_on(f'hep-concurrency build_type={build_type}', when=f'~lite build_type={build_type}')

        if build_type != "Debug":
           depends_on('boost', when=f'~lite build_type={build_type}') 
        else:
           depends_on('boost+debug', when='~lite build_type=Debug')

    if 'SPACKDEV_GENERATOR' in os.environ:
        generator = os.environ['SPACKDEV_GENERATOR']
        if generator.endswith('Ninja'):
            depends_on('ninja', type='build')

    def cmake_args(self):
        return [
            self.define("art_MODULE_PLUGINS", False),
            self.define("IGNORE_ABSOLUTE_TRANSITIVE_DEPENDENCIES", True),
            self.define("CMAKE_CXX_STANDARD", self.spec.variants["cxxstd"].value),
            self.define_from_variant("CETLIB_LITE", "lite"),
        ]

    def setup_build_environment(self, env):
        env.prepend_path("PATH", os.path.join(self.build_directory, "bin"))
        env.prepend_path("CET_PLUGIN_PATH", os.path.join(self.build_directory, "lib"))
        env.prepend_path("PERL5LIB", os.path.join(self.build_directory, "perllib"))
        env.set("CETLIB_DIR", self.prefix)
        sanitize_environments(env)

    def setup_run_environment(self, env):
        env.prepend_path("PERL5LIB", os.path.join(self.prefix, "perllib"))
        env.set("CETLIB_DIR", self.prefix)

    def setup_dependent_build_environment(self, env, dependent_spec):
        env.prepend_path("PATH", self.prefix.bin)
        env.prepend_path("PERL5LIB", os.path.join(self.prefix, "perllib"))
        env.set("CETLIB_DIR", self.prefix)

    def setup_dependent_run_environment(self, env, dependent_spec):
        env.prepend_path("PATH", self.prefix.bin)
        env.prepend_path("PERL5LIB", os.path.join(self.prefix, "perllib"))
        env.set("CETLIB_DIR", self.prefix)

    @run_after('install')
    def rename_README(self):
        import os
        os.rename( join_path(self.spec.prefix, "README"),
                   join_path(self.spec.prefix, "README_%s"%self.spec.name))

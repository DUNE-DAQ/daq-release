import os

from spack_repo.builtin.build_systems.generic import Package
from spack.package import *
from spack.util.environment import is_system_path

class Uhal(Package):

    homepage = "https://github.com/ipbus/"
    url      = "https://codeload.github.com/ipbus/ipbus-software/tar.gz/refs/tags/v2.8.1"

    version('2.8.18', sha256='72fb2b34ccaadc9db4032616e3ee25e7974ebb93aaf7aab45b432219307d2060', extension='tar.gz')

    #depends_on('boost@1.75.0+debug', type='build')
    depends_on('boost', type='build')
    depends_on('pugixml', type=('build', 'link', 'run'))
    depends_on('gettext', type=('build', 'link', 'run'))
    depends_on('py-pybind11', type=('build', 'link', 'run'))
    depends_on('py-setuptools', type=('build', 'run'))


    #patch("support_python3.12.patch", sha256="839dfda2b717d5917f1b126e8c4f5f0fb2dac5debd50018e19778803653c671f", when="@2.8.18: ^python@3.12:")
    patch("support_python3.12.patch", sha256="839dfda2b717d5917f1b126e8c4f5f0fb2dac5debd50018e19778803653c671f", when="@2.8.18:")

    def setup_build_environment(self,env):
        spec=self.spec
        env.set('Set','uhal')


        def add_include_path(dep_name):
            include_path = spec[dep_name].prefix.include
            if not is_system_path(include_path):
                env.append_path('SPACK_INCLUDE_DIRS', include_path)

        # With that done, let's go fixing those deps
        add_include_path('boost')
        add_include_path('pugixml')

        env.set('EXTERN_BOOST_INCLUDE_PREFIX', spec['boost'].prefix.include.boost)
        env.set('EXTERN_BOOST_LIB_PREFIX', spec['boost'].prefix.lib)
        env.set('EXTERN_PUGIXML_INCLUDE_PREFIX', spec['pugixml'].prefix.include)
        env.set('EXTERN_PUGIXML_LIB_PREFIX', spec['pugixml'].prefix.lib64)

    def setup_run_environment(self, env):
        if self.spec['python'].satisfies('@3.8'):
            env.prepend_path('PYTHONPATH', os.path.join(self.prefix.lib, "python3.8/site-packages"))
        if self.spec['python'].satisfies('@3.10'):
            env.prepend_path('PYTHONPATH', os.path.join(self.prefix.lib, "python3.10/site-packages"))
        if self.spec['python'].satisfies('@3.11'):
            env.prepend_path('PYTHONPATH', os.path.join(self.prefix.lib, "python3.11/site-packages"))
        if self.spec['python'].satisfies('@3.12'):
            env.prepend_path('PYTHONPATH', os.path.join(self.prefix.lib, "python3.12/site-packages"))

    @run_before("install")
    def add_cmake_metadata(self):
        source = self.stage.source_path
        copy(join_path(os.path.dirname(__file__), "uhalConfig.cmake"), source)
        copy(join_path(os.path.dirname(__file__), "uhalTargets.cmake"), source)
        copy(
            join_path(os.path.dirname(__file__), "uhalConfigVersion.cmake.v2.8.18"),
            join_path(source, "uhalConfigVersion.cmake"),
        )


    def install(self, spec, prefix):
        dest=prefix
        make()
#        make('install')
        make('prefix=' + dest, 'install')
        install('uhalConfig.cmake',prefix)
        install('uhalConfigVersion.cmake',prefix)
        install('uhalTargets.cmake',prefix)

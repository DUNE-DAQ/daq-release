# Copyright Spack Project Developers. See COPYRIGHT for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.python import PythonPackage

from spack.package import *


class PyJsonnet(PythonPackage):
    """Python bindings to the Jsonnet C library."""

    homepage = "https://jsonnet.org/ref/bindings.html"
    url = "https://pypi.io/packages/source/j/jsonnet/jsonnet-0.16.0.tar.gz"

    version("0.16.0", sha256="4d6eff8c17e146dccd244eda45317577cd5e264ce8d5d0676f1f36afdc01307e")

    depends_on("py-setuptools", type="build")

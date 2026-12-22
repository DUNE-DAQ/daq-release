# Copyright Spack Project Developers. See COPYRIGHT for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.bundle import BundlePackage

from spack.package import *


class Externals(BundlePackage):
    """DUNE DAQ external packages for a development environment."""

    homepage = "https://dune-daq-sw.readthedocs.io/en/latest/"

    version("UB_DEV_261203_A10")

    variant(
        "dev",
        default=True,
        description="Include build dependencies for a development environment",
    )
    variant(
        "subset",
        values=("fddaq", "nddaq"),
        default="fddaq",
        description="Select a subset of external packages",
    )

    depends_on("devtools@UB_DEV_261203_A10", when="+dev")

    depends_on("boost@1.85.0 cxxstd=2a", when="subset=fddaq")
    depends_on("cetlib@3.18.01 +lite", when="subset=fddaq")
    depends_on("trace@3.24.00", when="subset=fddaq")
    depends_on("nlohmann-json@3.12.0", when="subset=fddaq")
    depends_on("pistache@fddaq-v5.6.0", when="subset=fddaq")
    depends_on("highfive@2.9.0 +mpi", when="subset=fddaq")
    depends_on("hdf5@1.14.3 +mpi+threadsafe", when="subset=fddaq")
    depends_on("libarchive@3.7.1 crypto=systemssl", when="subset=fddaq")
    depends_on("libzmq@4.3.5", when="subset=fddaq")
    depends_on("cppzmq@4.10.0", when="subset=fddaq")
    depends_on("msgpack-c@3.3.0", when="subset=fddaq")
    depends_on("py-pybind11@2.12.0", when="subset=fddaq")
    depends_on("py-pybind11-stubgen@2.5.5", when="subset=fddaq")
    depends_on("uhal@2.8.18", when="subset=fddaq")
    depends_on("librdkafka@2.15.0", when="subset=fddaq")
    depends_on("protobuf@4.24.4", when="subset=fddaq")
    depends_on("grpc@1.65.1 cxxstd=17", when="subset=fddaq")
    depends_on("felix-software@fddaq-v5.3.0", when="subset=fddaq")
    depends_on("folly@2025.11.24.00 cxxstd=2a", when="subset=fddaq")
    depends_on("cli11@2.3.2", when="subset=fddaq")
    depends_on("intel-tbb@2021.9.0", when="subset=fddaq")
    depends_on("dpdk@22.11", when="subset=fddaq")
    depends_on("fmt@8.1.1 cxxstd=17 +shared", when="subset=fddaq")
    depends_on("py-anyconfig@0.14.0", when="subset=fddaq")
    depends_on("py-jsonnet@0.16.0", when="subset=fddaq")
    depends_on("rclone@1.69.1", when="subset=fddaq")
    depends_on("libtorrent@2.0.9", when="subset=fddaq")
    depends_on("cyrus-sasl@2.1.28", when="subset=fddaq")
    depends_on("libevent@2.1.12 ~openssl", when="subset=fddaq")
    depends_on("glib@2.80.5", when="subset=fddaq")
    depends_on("openmpi@5.0.9", when="subset=fddaq")

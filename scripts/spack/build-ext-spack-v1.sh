#!/bin/bash

# Example usage:

# docker run -it --name <some descriptive name> \
    # -e "EXT_VERSION=2.4" -e "DAQ_RELEASE=EXT2.4ADD" \
    # -e "SPACK_VERSION=1.2.3" -e "GCC_VERSION=14.3.0" -e "ARCH=linux-almalinux10-x86_64" \
    # -v <location of freshly-checked-out daq-release repo>:/daq-release \
    # -v <location of local directory for log output>:/log \
    # -v <location of local area for installation>:/cvmfs/dunedaq.opensciencegrid.org \
    # ghcr.io/dune-daq/alma10-spack:latest

# When in the container, run:
# /daq-release/scripts/spack/build-ext-spack-v1.sh (false)   # Adding false means script tries to pick up where it left off

# n.b. This script will not work with any Spack version prior to v1.0

if [[ -z $1 ]]; then
    fresh_build=true
else
    fresh_build=$1
fi

if [[ ! -n $EXT_VERSION || ! -n $SPACK_VERSION || ! -n $GCC_VERSION || ! -n $ARCH || ! -n $DAQ_RELEASE ]]; then
    echo "Error: at least one of the environment variables needed by this script is unset. Exiting..." >&2
    exit 1
fi

if [[ "$SPACK_VERSION" == "1.2.3" ]]; then
    export SPACK_PACKAGE_API=2.5
else
    echo "Error: need to confirm the Spack package API for the version of Spack you requested to run this script" >&2
    exit 105
fi


starttime=$( date )

thisdir="$(dirname "$(realpath "$0")")"

export DAQ_RELEASE_DIR=/daq-release

set -o pipefail   # So tee doesn't swallow return values

## Step 0 -- sanity check(s)

test -d $DAQ_RELEASE_DIR                   || exit 2
test -d /cvmfs/dunedaq.opensciencegrid.org || exit 3
test -d /log                               || exit 4   

if [[ -d /root/.spack ]]; then
    read -r -p "/root/.spack found; delete (y/n)?" response

    if [[ $response =~ [yY] ]]; then
	echo "Removing /root/.spack"
	rm -rf /root/.spack
	sleep 2
    else
	echo "Not removing /root/.spack"
	sleep 2
    fi
fi

## Step 1 -- obtain and set up spack
export SPACK_EXTERNALS=/cvmfs/dunedaq.opensciencegrid.org/spack/externals/ext-v${EXT_VERSION}
mkdir -p $SPACK_EXTERNALS
cd $SPACK_EXTERNALS

if [[ ! -d  spack-${SPACK_VERSION} ]]; then
   wget https://github.com/spack/spack/archive/refs/tags/v${SPACK_VERSION}.tar.gz || exit 5
   tar xf v${SPACK_VERSION}.tar.gz

   rm -f v${SPACK_VERSION}.tar.gz
else
    echo "ALREADY HAVE DIRECTORY $PWD/spack-${SPACK_VERSION}; WILL SKIP INSTALLATION OF SPACK AREA"
fi

source $SPACK_EXTERNALS/spack-${SPACK_VERSION}/share/spack/setup-env.sh || exit 6

if [[ ! -d $SPACK_ROOT/etc/spack/defaults/base ]]; then
    echo "Unable to find expected directory $SPACK_ROOT/etc/spack/defaults/base; are you using a Spack v1.0 or above? Exiting..." >&2
    exit 102
fi

## Step 2 -- add spack repos

if $fresh_build; then

### Step 2.0 -- wipe out any pre-existing repos
    rm -rf $SPACK_EXTERNALS/spack-${SPACK_VERSION}/spack_repo \
       $SPACK_ROOT/etc/spack/defaults/base/repos.yaml

    mkdir -p $SPACK_EXTERNALS/spack-${SPACK_VERSION}/spack_repo
    
### Step 2.1 -- add spack repos for external packages maintained by DUNE DAQ
    
    cp -rp $DAQ_RELEASE_DIR/spack-repos/externals-spack-v1 $SPACK_EXTERNALS/spack-${SPACK_VERSION}/spack_repo/nonbuiltin_externals
    find $SPACK_EXTERNALS/spack-${SPACK_VERSION}/spack_repo/nonbuiltin_externals | xargs chmod a+rx  # Needed to ensure users' work areas will be able to access files here

### Step 2.2 -- add spack repos for DUNE DAQ packages

    pushd $DAQ_RELEASE_DIR

    cmd="python3 scripts/spack/make-release-repo.py -u \
-i configs/coredaq/fddaq-develop/release.yaml \
-t spack-repos/coredaq-repo-template-spack-v1 \
-r ${DAQ_RELEASE} \
-o ${SPACK_EXTERNALS}/spack-${SPACK_VERSION}/spack_repo \
-b develop
"

    echo $cmd
    $cmd

    if [[ "$?" != "0" ]]; then
	echo "There was a problem running $cmd ; exiting..." >&2
	exit 100
    fi
    
    popd

    # make-release-repo.py creates repo whose directory is
    # called spack-repo, while Spack v1 requires repos to be in a
    # subdirectory called spack_repo. Yes, it's confusing. 

    make_release_repo_outdir=${SPACK_EXTERNALS}/spack-${SPACK_VERSION}/spack_repo/spack-repo

    if [[ -d $make_release_repo_outdir ]] ; then
	mv ${SPACK_EXTERNALS}/spack-${SPACK_VERSION}/spack_repo/spack-repo $SPACK_EXTERNALS/spack-${SPACK_VERSION}/spack_repo/coredaq || exit 110
    else
	echo "make-release-repo.py returned 0, but no $make_release_repo_outdir directory is found; some assumption is being broken. Exiting..." >&2
	exit 101
    fi

### Step 2.2.1 - at least for now, don't touch make-release-repo.py,
### which creates a repo.yaml file that's incompatible with Spack
### v1. Instead, create it by hand here, and clobber the created one
### with it

    if [[ -e ${SPACK_EXTERNALS}/spack-${SPACK_VERSION}/spack_repo/coredaq/repo.yaml ]]; then
	rm -f ${SPACK_EXTERNALS}/spack-${SPACK_VERSION}/spack_repo/coredaq/repo.yaml
    else
	echo "there's a flaw in your logic somewhere" >&2
	exit 106
    fi

cat <<EOT > ${SPACK_EXTERNALS}/spack-${SPACK_VERSION}/spack_repo/coredaq/repo.yaml
repo:
  namespace: 'coredaq'
  api: v${SPACK_PACKAGE_API}
EOT

### Step 2.3 -- change spack repos.yaml to include the two repos created above

# Commit e1800558a719db8096e25e670c4368cf2bdc3b37 was the most recent
# commit of spack-packages prior to Spack v1.2.3 being released on
# Dec. 16, 2026
    
# cat <<EOT > $SPACK_ROOT/etc/spack/defaults/base/repos.yaml
# repos:
#   builtin:
#     git: https://github.com/spack/spack-packages.git
#     commit: e1800558a719db8096e25e670c4368cf2bdc3b37
# EOT

cat <<EOT > $SPACK_ROOT/etc/spack/defaults/base/repos.yaml
repos:
  coredaq: ${SPACK_EXTERNALS}/spack-${SPACK_VERSION}/spack_repo/coredaq
  nonbuiltin_externals: ${SPACK_EXTERNALS}/spack-${SPACK_VERSION}/spack_repo/nonbuiltin_externals
  builtin:
    git: https://github.com/spack/spack-packages.git
    commit: e1800558a719db8096e25e670c4368cf2bdc3b37
EOT


## Step 3 -- update spack config

    cp  $DAQ_RELEASE_DIR/misc/spack-${SPACK_VERSION}-config/config.yaml $SPACK_EXTERNALS/spack-${SPACK_VERSION}/etc/spack/defaults/
    cp  $DAQ_RELEASE_DIR/misc/spack-${SPACK_VERSION}-config/modules.yaml $SPACK_EXTERNALS/spack-${SPACK_VERSION}/etc/spack/defaults/
    cp  $DAQ_RELEASE_DIR/misc/spack-${SPACK_VERSION}-config/concretizer.yaml $SPACK_EXTERNALS/spack-${SPACK_VERSION}/etc/spack/defaults/

fi # $fresh_build

## Step 4 -- install compiler

spack compiler find

spack find gcc@${GCC_VERSION} +binutils arch=${ARCH}
retval=$?

# "--deprecated" argument there since thanks to the addition of gcc
# 14.4.0 in https://github.com/spack/spack-packages/pull/5934, 14.3.0
# got marked deprecated for no apparent good reason beyond just "it's
# not the newest in the 14 series"

if $fresh_build || [[ "$retval" != "0" ]]; then
    spack install --deprecated gcc@${GCC_VERSION} +binutils arch=${ARCH} |& tee /log/spack_install_gcc.txt || exit 8
fi

echo "Hack alert, using a specific hash for gcc"
spack load /gmfzriu || exit 12
#spack load gcc@${GCC_VERSION} || exit 12

spack compiler find || exit 13

#if [[ -e $HOME/.spack/linux/compilers.yaml ]]; then
#    mv $HOME/.spack/linux/compilers.yaml  $SPACK_EXTERNALS/spack-${SPACK_VERSION}/etc/spack/defaults/linux/
#fi
spack compiler list

gcc_hash=$( spack find -l --loaded gcc@${GCC_VERSION} | sed -r -n 's/^(\w{7}) gcc.*/\1/p' )

spack clean -a

cp -rp $DAQ_RELEASE_DIR/spack-repos/externals/packages/umbrella $(spack location -p coredaq)

## Step 5 -- check all specs, then install

coredaq_spec="coredaq@${DAQ_RELEASE} build_type=RelWithDebInfo arch=${ARCH}"

dbe_spec="dbe build_type=RelWithDebInfo arch=${ARCH} ^qt@5.15.9:~sql~ssl~tools"

#boost_spec="boost@1.85.0+atomic+chrono~clanglibcpp+container+context~contract~coroutine+date_time~debug+exception~fiber+filesystem+graph~graph_parallel~icu+iostreams~json+locale+log+math~mpi+multithreaded~nowide~numpy~pic+program_options~python+random+regex+serialization+shared+signals~singlethreaded~stacktrace+system~taggedlayout+test+thread+timer~type_erasure~versionedlayout+wave"

boost_spec="boost@1.85.0"

llvm_spec="llvm@19.1.7~gold~libomptarget~lld~lldb~lua~polly build_type=MinSizeRel compiler-rt=none libcxx=none libunwind=none targets=none arch=${ARCH}"

dpdk_spec="dpdk max_lcores=512"

#umbrella_spec="umbrella ^$coredaq_spec ^$dbe_spec ^$llvm_spec ^$boost_spec ^$dpdk_spec"

echo "JCF, Dec-12-2025: FOR DEVELOPMENT PURPOSES, SKIPPING llvm AND dbe BUILDS FOR NOW" >&2
umbrella_spec="umbrella ^gcc@14.3.0 ^$coredaq_spec ^$boost_spec ^$dpdk_spec"

#echo "JCF, Dec-17-2025: also force version of py-openpyxl" >&2

#umbrella_spec="umbrella ^$coredaq_spec ^$dbe_spec ^$boost_spec ^$dpdk_spec ^py-openpyxl@3.1.2"
#umbrella_spec="umbrella ^$coredaq_spec ^$dbe_spec ^$boost_spec ^$dpdk_spec"

echo $umbrella_spec

if $fresh_build || [[ ! -e umbrella_build_semaphore ]]; then
    spack spec -l -t --reuse $umbrella_spec |& tee /log/spack_spec_umbrella.txt || exit 9
    spack install --reuse $umbrella_spec |& tee /log/spack_install_umbrella.txt || exit 10

    rm -f umbrella_build_semaphore
    echo "The existence of this file means the umbrella package was built" > umbrella_build_semaphore
else
    echo "Spotted a file called $PWD/umbrella_build_semaphore; will skip spack install of the umbrella package"
fi

## Step 6 -- install graphviz, useful for generating plots after
## daqconf's create_config_plot program has created a DOT file

spack install --reuse graphviz@8.0.5~doc+expat~ghostscript~gtkplus~gts~java~libgd~pangocairo~poppler~qt~quartz~x build_system=autotools arch=${ARCH} || exit 11

## Step 7 -- remove DAQ packages and umbrella packages

for pkg in daq-cmake externals devtools systems; do
    echo "Uninstalling $pkg"
    spack uninstall -y --all --dependents $pkg || echo "Spack uninstall of $pkg returned nonzero" >> /log/uninstallations.txt
done

# Step 8 -- remove any unneeded externals (build-only packages, and those which are dependencies of build-only packages only)

. $SPACK_EXTERNALS/spack-${SPACK_VERSION}/share/spack/setup-env.sh

build_only_packages=$( cat /log/spack_spec_umbrella.txt | sed -r -n 's/.*\[b   \] +\^([^@]+).*/\1/p' )

#echo "FOR DEVELOPMENT PURPOSES, SKIPPING UNINSTALLATION OF BUILD-ONLY DEPENDENCIES"
for pkg in $build_only_packages; do
    echo "Uninstalling $pkg"
    spack uninstall -y $pkg || echo "Spack uninstall of $pkg returned nonzero" >> /log/uninstallations.txt
done

# Now packages which are dependencies of build-only packages
for pkg in py-hatch-vcs py-setuptools-scm py-typing-extensions go-bootstrap git openssh krb5 libidn2 docbook-xsl docbook-xml go libunistring gmake diffutils sed libtool bison flex autoconf automake openssl; do
    echo "Uninstalling $pkg"
    spack uninstall -y $pkg || echo "Spack uninstall of $pkg returned nonzero; this likely means it had already been uninstalled" >> /log/uninstallations.txt
done

spack find -l | sort |& tee /log/externals_list.txt

spack clean -a

endtime=$( date )

echo "Externals build complete"
echo "Start time: $starttime"
echo "End time: $endtime"


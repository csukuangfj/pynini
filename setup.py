# Copyright 2016-2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# For general information on the Pynini grammar compilation library, see
# pynini.opengrm.org.
"""Setup for Pynini.

OpenFst is resolved at build time and linked *statically* into the two
extension modules (like kaldifst does), so the wheels are self-contained:

1. If OPENFST_ROOT is set, use that prebuilt tree (static libs required).
2. Else if OPENFST_SOURCE_DIR is set, CMake-build that source tree.
3. Else download the pinned OpenFst tarball (csukuangfj/openfst v1.8.5) and
   CMake-build it into build/.

PYNINI_CMAKE_ARGS is appended to the OpenFst CMake configure line (e.g.
"-A Win32"), mirroring kaldifst's KALDIFST_CMAKE_ARGS.
"""

import os
import os.path
import pathlib
import platform
import re
import shlex
import shutil
import subprocess
import sys
import sysconfig
import tarfile
import time
import urllib.request
import urllib.error

from Cython.Build import cythonize
from setuptools import Extension
from setuptools import find_packages
from setuptools import setup
from setuptools.command.build_ext import build_ext

this_directory = pathlib.Path(os.path.abspath(os.path.dirname(__file__)))

# Keep in sync with ../kaldifst/cmake/openfst.cmake.
OPENFST_TARBALL_URL = (
    "https://github.com/csukuangfj/openfst/archive/refs/tags/"
    "v1.8.5-2026-11-21.tar.gz"
)
OPENFST_TARBALL_SHA256 = (
    "9ea090fd9b17cf4edfbc47ab49f0645d1b70eb48cd21047c1897509c379a9ef1"
)
OPENFST_TARBALL_NAME = "openfst-1.8.5-2026-11-21.tar.gz"

# Only the OpenFst extensions pynini actually uses: script, FAR, PDT, MPDT
# (see extensions/cpywrapfst.pxd and extensions/cpynini.pxd).
OPENFST_CMAKE_ARGS = [
    "-DCMAKE_BUILD_TYPE=Release",
    "-DBUILD_SHARED_LIBS=OFF",
    "-DCMAKE_POSITION_INDEPENDENT_CODE=ON",
    "-DBUILD_TESTING=OFF",
    "-DHAVE_BIN=OFF",
    "-DHAVE_SCRIPT=ON",
    "-DHAVE_FAR=ON",
    "-DHAVE_PDT=ON",
    "-DHAVE_MPDT=ON",
    "-DHAVE_COMPACT=OFF",
    "-DHAVE_COMPRESS=OFF",
    "-DHAVE_CONST=OFF",
    "-DHAVE_FSTS=OFF",
    "-DHAVE_GRM=OFF",
    "-DHAVE_LINEAR=OFF",
    "-DHAVE_LOOKAHEAD=OFF",
    "-DHAVE_NGRAM=OFF",
    "-DHAVE_SPECIAL=OFF",
]

# Static archives in link order: dependents before dependencies (GNU ld).
OPENFST_LIBS = [
    "fstmpdtscript",
    "fstpdtscript",
    "fstfarscript",
    "fstfar",
    "fstscript",
    "fst",
]


def is_windows():
    return platform.system() == "Windows"


def is_macos():
    return platform.system() == "Darwin"


def compiler_is_clang():
    if is_windows():
        return False
    cxx = os.environ.get("CXX", "") or sysconfig.get_config_var("CXX") or ""
    if "clang" in cxx.lower():
        return True
    # The Apple toolchain is clang even when it is named g++.
    return is_macos()


def get_windows_build_args():
    # MSVC runs out of memory with full parallelism on these huge TUs
    # (same workaround as kaldifst/setup.py).
    return "/m:1 /p:CL_MPCount=1 /p:UseMultiToolTask=false"


def run_command(args, cwd=None):
    print(f"Running: {' '.join(args)}")
    subprocess.run(args, cwd=cwd, check=True)


def download_openfst(dest_dir):
    """Downloads (or locates) the pinned OpenFst tarball; returns its path."""
    possible_file_locations = [
        pathlib.Path.home() / "Downloads" / OPENFST_TARBALL_NAME,
        pathlib.Path("/tmp") / OPENFST_TARBALL_NAME,
        this_directory / OPENFST_TARBALL_NAME,
    ]
    for f in possible_file_locations:
        if f.exists():
            print(f"Using pre-downloaded OpenFst tarball {f}")
            return f

    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, OPENFST_TARBALL_NAME)
    if not os.path.exists(dest):
        print(f"Downloading {OPENFST_TARBALL_URL} -> {dest}")
        # Timeouts + retries: an unbounded download can hang the CI job for
        # hours until GitHub kills it.
        last_error = None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(
                        OPENFST_TARBALL_URL, timeout=120) as response:
                    with open(dest + ".part", "wb") as out:
                        shutil.copyfileobj(response, out)
                os.replace(dest + ".part", dest)
                last_error = None
                break
            except (urllib.error.URLError, OSError, TimeoutError) as e:
                last_error = e
                print(f"Download attempt {attempt + 1} failed: {e}")
                time.sleep(5 * (attempt + 1))
        if last_error is not None:
            raise RuntimeError(
                f"Failed to download {OPENFST_TARBALL_URL}: {last_error}"
            )

    import hashlib

    sha256 = hashlib.sha256()
    with open(dest, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            sha256.update(chunk)
    if sha256.hexdigest() != OPENFST_TARBALL_SHA256:
        raise RuntimeError(
            f"SHA256 mismatch for {dest}: {sha256.hexdigest()} != "
            f"{OPENFST_TARBALL_SHA256}"
        )
    return dest


def extract_openfst(tarball, dest_dir):
    if os.path.exists(dest_dir):
        shutil.rmtree(dest_dir)
    os.makedirs(dest_dir, exist_ok=True)
    with tarfile.open(tarball) as tar:
        tar.extractall(dest_dir)
    entries = [e for e in os.listdir(dest_dir) if not e.startswith(".")]
    if len(entries) != 1:
        raise RuntimeError(f"Unexpected tarball layout in {dest_dir}: {entries}")
    return os.path.join(dest_dir, entries[0])


def osx_cmake_args():
    """Derives CMake arch/deployment flags from the distutils environment."""
    args = []
    archflags = os.environ.get("ARCHFLAGS", "")
    archs = re.findall(r"-arch\s+(\S+)", archflags)
    if archs:
        args.append(f"-DCMAKE_OSX_ARCHITECTURES={';'.join(archs)}")
    deployment_target = os.environ.get("MACOSX_DEPLOYMENT_TARGET", "")
    if deployment_target:
        args.append(f"-DCMAKE_OSX_DEPLOYMENT_TARGET={deployment_target}")
    return args


def find_openfst_include(root):
    for candidate in ("include", "src/include"):
        path = os.path.join(root, candidate)
        if os.path.isfile(os.path.join(path, "fst", "fst.h")):
            return path
    return None


def find_openfst_lib_dir(root):
    for candidate in ("lib", "lib64", "lib/Release", "Release", ""):
        path = os.path.join(root, candidate)
        if not os.path.isdir(path):
            continue
        for name in OPENFST_LIBS:
            static = (
                os.path.join(path, name + ".lib")
                if is_windows()
                else os.path.join(path, "lib" + name + ".a")
            )
            if os.path.isfile(static):
                return path
    return None


def static_archives(lib_dir):
    """Returns full paths of the OpenFst static archives in link order."""
    archives = []
    for name in OPENFST_LIBS:
        static = (
            os.path.join(lib_dir, name + ".lib")
            if is_windows()
            else os.path.join(lib_dir, "lib" + name + ".a")
        )
        if not os.path.isfile(static):
            raise RuntimeError(
                f"Static OpenFst archive not found: {static}\n"
                "Wheels must link OpenFst statically; a shared-only build "
                "produces wheels that fail with 'Library not loaded: "
                "libfst*.dylib'."
            )
        archives.append(static)
    return archives


def build_openfst(source_dir, install_prefix):
    build_dir = os.path.join(install_prefix + "-build")
    os.makedirs(build_dir, exist_ok=True)
    cmake_args = [
        f"-DCMAKE_INSTALL_PREFIX={install_prefix}",
    ] + OPENFST_CMAKE_ARGS
    if not is_windows():
        # CMAKE_CXX_FLAGS is empty by default on Unix, so overriding it is
        # safe and keeps the static libs consistent with the extension TUs.
        # On Windows the fork's CMakeLists defines FST_NO_DYNAMIC_LINKING
        # itself and overriding CMAKE_CXX_FLAGS would drop CMake's defaults
        # (/EHsc /GR ...): MSVC then warns C4530 on every translation unit.
        cmake_args.append("-DCMAKE_CXX_FLAGS=-DFST_NO_DYNAMIC_LINKING=1")
    if is_macos():
        cmake_args += osx_cmake_args()
    cmake_args += shlex.split(os.environ.get("PYNINI_CMAKE_ARGS", ""))
    run_command(["cmake", "-S", source_dir, "-B", build_dir] + cmake_args)

    build_cmd = ["cmake", "--build", build_dir, "--config", "Release",
                 "--target", "install"]
    if is_windows():
        build_cmd += ["--"] + get_windows_build_args().split()
    else:
        build_cmd += ["--parallel", str(os.cpu_count() or 4)]
    run_command(build_cmd)


def resolve_openfst():
    """Returns (include_dir, lib_dir) for OpenFst, building it if needed."""
    root = os.environ.get("OPENFST_ROOT", "")
    if root:
        include_dir = find_openfst_include(root)
        lib_dir = find_openfst_lib_dir(root)
        if include_dir is None or lib_dir is None:
            raise RuntimeError(
                f"OPENFST_ROOT={root} does not look like an OpenFst install "
                "(need include/fst/fst.h and the static libraries)"
            )
        static_archives(lib_dir)  # fail fast if only shared libs are present
        return include_dir, lib_dir

    install_prefix = os.environ.get(
        "OPENFST_INSTALL_PREFIX", str(this_directory / "build" / "openfst-install")
    )
    stamp = os.path.join(install_prefix, "openfst-" + OPENFST_TARBALL_SHA256)
    lib_dir = find_openfst_lib_dir(install_prefix) if os.path.isdir(install_prefix) else None
    include_dir = find_openfst_include(install_prefix) if os.path.isdir(install_prefix) else None
    if os.path.isfile(stamp) and include_dir and lib_dir:
        print(f"Reusing OpenFst install at {install_prefix}")
        return include_dir, lib_dir

    source_dir = os.environ.get("OPENFST_SOURCE_DIR", "")
    if not source_dir:
        tarball = download_openfst(str(this_directory / "build" / "openfst-download"))
        source_dir = extract_openfst(
            tarball, str(this_directory / "build" / "openfst-source")
        )
    print(f"Building OpenFst from {source_dir} into {install_prefix}")
    build_openfst(source_dir, install_prefix)

    include_dir = find_openfst_include(install_prefix)
    lib_dir = find_openfst_lib_dir(install_prefix)
    if include_dir is None or lib_dir is None:
        raise RuntimeError(
            f"OpenFst install at {install_prefix} is incomplete"
        )
    with open(stamp, "w") as f:
        f.write(source_dir + "\n")
    return include_dir, lib_dir


def compile_args():
    if is_windows():
        # /J: unsigned char (parity with -funsigned-char); /bigobj: the
        # generated _pynini.cpp is huge. /wd4018: signed/unsigned comparisons
        # inside OpenFst headers (the MSVC twin of -Wsign-compare).
        return [
            "/std:c++17",
            "/EHsc",
            "/bigobj",
            "/J",
            "/wd4018",
            "/wd4244",
            "/wd4267",
            "/wd4291",
            "/wd4305",
            "/wd4996",
        ]
    args = [
        "-std=c++17",
        "-Wno-register",
        "-Wno-deprecated-declarations",
        "-Wno-unused-function",
        "-Wno-unused-local-typedefs",
        # OpenFst headers trip -Wsign-compare (StateId vs size_type),
        # -Woverloaded-virtual (MutableFst::operator= hidden) and, on GCC 12+,
        # -Wdangling-pointer (bi-table.h's cached current_entry_). All three
        # fire on template instantiation from the extension TUs.
        "-Wno-sign-compare",
        "-Wno-overloaded-virtual",
        "-funsigned-char",
    ]
    if not compiler_is_clang():
        # GCC 12+ only; clang does not know this option (and warns about it).
        args.append("-Wno-dangling-pointer")
    else:
        # Apple's CPython build config enables -Wunreachable-code; the
        # Cython-generated unicode helpers trip it (constant-folded range
        # checks for narrow integer arguments).
        args.append("-Wno-unreachable-code")
    if is_macos():
        args.append("-stdlib=libc++")
    return args


def define_macros():
    # generic-register.h includes <dlfcn.h> without FST_NO_DYNAMIC_LINKING,
    # which breaks MSVC; a self-contained static wheel cannot dlopen OpenFst
    # modules anyway.
    macros = [("FST_NO_DYNAMIC_LINKING", "1")]
    if is_windows():
        macros.append(("NOMINMAX", "1"))
    return macros


# Like kaldifst (whose setup.py names the extension "_kaldifst" but installs it
# into kaldifst/lib/): the extension modules keep their flat Cython names and
# are placed inside the packages' lib/ directories.
EXT_PACKAGE_DIRS = {
    "_pywrapfst": os.path.join("pywrapfst", "lib"),
    "_pynini": os.path.join("pynini", "lib"),
}


class BuildExtension(build_ext):
    def get_ext_fullpath(self, name):
        if name not in EXT_PACKAGE_DIRS:
            return super().get_ext_fullpath(name)
        filename = os.path.basename(super().get_ext_fullpath(name))
        return os.path.join(self.build_lib, EXT_PACKAGE_DIRS[name], filename)

    def build_extension(self, ext):
        include_dir, lib_dir = resolve_openfst()
        ext.include_dirs = [include_dir] + list(ext.include_dirs or [])
        ext.extra_objects = static_archives(lib_dir) + list(
            ext.extra_objects or []
        )
        ext.extra_compile_args = compile_args()
        ext.define_macros = define_macros() + list(ext.define_macros or [])
        if not is_windows():
            ext.libraries = list(ext.libraries or []) + ["m", "dl"]
        os.makedirs(os.path.dirname(self.get_ext_fullpath(ext.name)),
                    exist_ok=True)
        super().build_extension(ext)


pywrapfst = Extension(
    name="_pywrapfst",
    language="c++",
    sources=["extensions/_pywrapfst.pyx"],
)
pynini = Extension(
    name="_pynini",
    language="c++",
    sources=[
        "extensions/_pynini.pyx",
        "extensions/cdrewritescript.cc",
        "extensions/concatrangescript.cc",
        "extensions/crossscript.cc",
        "extensions/defaults.cc",
        "extensions/getters.cc",
        "extensions/lenientlycomposescript.cc",
        "extensions/optimizescript.cc",
        "extensions/pathsscript.cc",
        "extensions/stringcompile.cc",
        "extensions/stringcompilescript.cc",
        "extensions/stringfile.cc",
        "extensions/stringmapscript.cc",
        "extensions/stringprintscript.cc",
        "extensions/stringutil.cc",
    ],
)


with (this_directory / "README.md").open(encoding="utf8") as source:
    long_description = source.read()


def get_version(rel_path):
    # Searches through a file to find a `__version__ = "X.Y.Z"` string.
    # From https://packaging.python.org/guides/single-sourcing-package-version/.
    with (this_directory / rel_path).open(encoding="utf8") as fp:
        for line in fp:
            if line.startswith("__version__"):
                delim = '"' if '"' in line else "'"
                return line.split(delim)[1]
        else:
            raise RuntimeError("Unable to find version string.")


__version__ = get_version("pynini/__init__.py")


def main() -> None:
    setup(
        name="pynini",
        version=__version__,
        author="Kyle Gorman",
        author_email="kbg@google.com",
        description="Finite-state grammar compilation",
        long_description=long_description,
        long_description_content_type="text/markdown",
        url="https://pynini.opengrm.org",
        keywords=[
            "computational linguistics",
            "natural language processing",
            "speech recognition",
            "machine learning",
        ],
        classifiers=[
            "Programming Language :: Python :: 3.8",
            "Programming Language :: Python :: 3.9",
            "Programming Language :: Python :: 3.10",
            "Programming Language :: Python :: 3.11",
            "Programming Language :: Python :: 3.12",
            "Development Status :: 5 - Production/Stable",
            "Environment :: Other Environment",
            "Environment :: Console",
            "Intended Audience :: Developers",
            "License :: OSI Approved :: Apache Software License",
            "Operating System :: OS Independent",
            "Topic :: Software Development :: Libraries :: Python Modules",
            "Topic :: Text Processing :: Linguistic",
            "Topic :: Scientific/Engineering :: Artificial Intelligence",
            "Topic :: Scientific/Engineering :: Mathematics",
        ],
        license="Apache 2.0",
        ext_modules=cythonize([pywrapfst, pynini]),
        packages=find_packages(exclude=["scripts", "tests"]),
        package_data={
            "pywrapfst": ["__init__.pyi", "py.typed"],
            "pynini": ["__init__.pyi", "py.typed"],
            "pynini.examples": ["py.typed"],
            "pynini.export": ["py.typed"],
            "pynini.lib": ["py.typed"],
        },
        cmdclass={"build_ext": BuildExtension},
        zip_safe=False,
    )


if __name__ == "__main__":
    main()

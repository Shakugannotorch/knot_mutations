import re, sys, subprocess, os, shutil, glob, pathlib, tarfile
from setuptools import setup, Command
from setuptools.command.build_py import build_py

sqlite_files = ["mutation_certificates_3-16c.sqlite", "mutation_classes_3-16c.sqlite"]


def check_call(args):
    try:
        subprocess.check_call(args)
    except subprocess.CalledProcessError:
        executable = args[0]
        command = [a for a in args if not a.startswith("-")][-1]
        raise RuntimeError(command + " failed for " + executable)


class Clean(Command):
    """
    Removes the usual build/dist/egg-info directories as well as the
    sqlite database files.
    """

    user_options = []

    def initialize_options(self):
        pass

    def finalize_options(self):
        pass

    def run(self):
        for dir in ["build", "dist"] + glob.glob("*.egg-info"):
            if os.path.exists(dir):
                shutil.rmtree(dir)
        for file in glob.glob("manifold_src/*.sqlite"):
            os.remove(file)


class BuildPy(build_py):
    """
    Rebuilds the sqlite database files if needed.
    """

    def run(self):
        super().run()
        out = (
            pathlib.Path("data")
            if self.editable_mode
            else pathlib.Path(self.build_lib, "knot_mutations", "sqlite_files")
        )
        out.mkdir(parents=True, exist_ok=True)
        for name in sqlite_files:
            archive = pathlib.Path("data", f"{name}.tar.bz2")
            target = out / name
            if not archive.exists():
                raise FileNotFoundError(f"Missing database archive: {archive}")
            if not target.exists() or archive.stat().st_mtime > target.stat().st_mtime:
                with tarfile.open(archive, "r:bz2") as tar:
                    tar.extractall(out, filter="data")
                if target.exists():
                    target.touch()  # mark as newer than the archive
            if not target.exists():
                raise RuntimeError(f"{archive} did not contain {target.name}")


class Release(Command):
    user_options = [("install", "i", "install the release into each Python")]

    def initialize_options(self):
        self.install = False

    def finalize_options(self):
        pass

    def run(self):
        pythons = os.environ.get("RELEASE_PYTHONS", sys.executable).split(",")
        check_call([pythons[0], "setup.py", "clean"])
        check_call([pythons[0], "setup.py", "bdist_wheel", "--universal"])
        check_call([pythons[0], "setup.py", "sdist"])
        if self.install:
            for python in pythons:
                check_call([python, "setup.py", "pip_install", "--no-build-wheel"])


class PipInstall(Command):
    user_options = [("no-build-wheel", "n", "assume wheel has already been built")]

    def initialize_options(self):
        self.no_build_wheel = False

    def finalize_options(self):
        pass

    def run(self):
        python = sys.executable
        check_call([python, "setup.py", "build"])
        if not self.no_build_wheel:
            check_call([python, "setup.py", "bdist_wheel", "--universal"])
        egginfo = "knot_mutations.egg-info"
        if os.path.exists(egginfo):
            shutil.rmtree(egginfo)
        wheels = glob.glob("dist" + os.sep + "*.whl")
        new_wheel = max(wheels, key=os.path.getmtime)
        check_call(
            [
                python,
                "-m",
                "pip",
                "install",
                "--upgrade",
                "--upgrade-strategy",
                "only-if-needed",
                new_wheel,
            ]
        )


class Test(Command):
    user_options = []

    def initialize_options(self):
        pass

    def finalize_options(self):
        pass

    def run(self):
        build_lib_dir = os.path.join("build", "lib")
        sys.path.insert(0, build_lib_dir)
        from knot_mutations.test import run_tests

        sys.exit(run_tests())


# Get version number from module
version = re.search(
    r"""__version__\s*=\s*['"]([^'"]+)['"]""", open("python_src/__init__.py").read()
).group(1)

setup(
    name="knot_mutations",
    version=version,
    packages=["knot_mutations", "knot_mutations/sqlite_files"],
    package_dir={"knot_mutations": "python_src", "knot_mutations/sqlite_files": "data"},
    package_data={"knot_mutations/sqlite_files": sqlite_files},
    install_requires=["spheorgram>=2.5a1", "snappy_16_knots>=1.21"],
    ext_modules=[],
    zip_safe=False,
    cmdclass={
        "release": Release,
        "build_py": BuildPy,
        "clean": Clean,
        "pip_install": PipInstall,
        "test": Test,
    },
)

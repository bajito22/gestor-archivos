from setuptools import setup, find_packages

setup(
    name="gestor-archivos",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        # otros módulos necesarios
    ],
    entry_points={
        "console_scripts": [
            "gestor=gestor_archivos.main:main",
        ],
    },
    author="Bajito22",
    description="Gestor de archivos modular",
    url="https://github.com/bajito22/gestor-archivos",
)

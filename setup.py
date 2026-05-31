# -*- coding: utf-8 -*-
from setuptools import setup, find_packages

setup(
    name="v-inf-simulator",
    version="0.9.0",
    author="Zheng Yiting",
    description="V\u221e Civilization Evolution Simulator based on FQESC Unified Equation",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/anomalyco/SiliconLifeOS",
    packages=["v_inf_simulator"],
    package_dir={"v_inf_simulator": "v_inf_simulator"},
    package_data={"v_inf_simulator": ["*.py"]},
    install_requires=[
        "numpy>=1.21.0",
    ],
    extras_require={
        "viz": ["matplotlib>=3.5.0"],
    },
    python_requires=">=3.8",
    classifiers=[
        "License :: OSI Approved :: Apache Software License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Sociology",
    ],
    entry_points={
        "console_scripts": [
            "v-inf-sim=v_inf_simulator.simulator:main",
        ],
    },
)

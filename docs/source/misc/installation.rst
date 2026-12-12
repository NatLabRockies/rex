Installation
============

.. include:: ../../../README.rst
   :start-after: Installing rex
   :end-before: Recommended Citation


Installing on Python 3.15
-------------------------

Until a compatible ``h5py`` release is available on PyPI, install its nightly
wheel before installing ``rex``. If you do not already have a Python 3.15
environment, you can create and activate one with conda::

    conda create --name rex315 python=3.15 pip
    conda activate rex315

In the active Python 3.15 environment, run these two commands in order::

    python -m pip install --pre --upgrade --only-binary=:all: --no-deps --index-url https://pypi.anaconda.org/scientific-python-nightly-wheels/simple "h5py>=3.17.0.dev0"
    python -m pip install NLR-rex

The first command installs the nightly ``h5py`` while the second command installs ``rex`` and
its remaining dependencies from PyPI. On other supported Python versions, skip the nightly
command and install ``rex`` normally.


Command Line Tools
==================

.. include:: ../../../README.rst
   :start-after: rex command line tools
   :end-before: Using Eagle Env

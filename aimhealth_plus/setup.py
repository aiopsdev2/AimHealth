from setuptools import setup, find_packages

with open("requirements.txt") as f:
    install_requires = f.read().strip().split("\n")

setup(
    name="aimhealth_plus",
    version="0.1.0",
    description="AimHealth+ — Unified HIS/ERP Platform for Philippine Hospitals",
    author="HyperNet - Internet & Business Solutions, Inc.",
    author_email="dev@hypernet.ph",
    packages=find_packages(),
    zip_safe=False,
    include_package_data=True,
    install_requires=install_requires,
)

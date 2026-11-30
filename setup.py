from setuptools import find_packages, setup

setup(
    name="imgclf",
    version="0.1.0",
    description="End-to-end image classification with DVC, MLflow and CI/CD",
    package_dir={"": "src"},
    packages=find_packages("src"),
    python_requires=">=3.10",
)

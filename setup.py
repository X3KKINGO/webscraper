from setuptools import setup, find_packages

setup(
    name="webscraper",
    version="0.4.0",
    author="X3KKiNgO",
    author_email="x3kkingo@gmail.com",
    description="Web Scraper i fuqishëm me Deep URL Discovery, Multi-Threading dhe CLI",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/X3KKiNgO/webscraper",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Internet :: WWW/HTTP :: Indexing/Search",
        "Development Status :: 5 - Production/Stable",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.28.0",
        "beautifulsoup4>=4.11.0",
        "lxml>=4.9.0",
    ],
    entry_points={
        "console_scripts": [
            "webscraper=webscraper.cli:main",
        ],
    },
)

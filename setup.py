from setuptools import setup, find_packages

setup(
    name="gesture-subway-surfers",
    version="1.0.0",
    description="Real-time gesture-controlled Subway Surfers using MediaPipe",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.9,<3.12",
    install_requires=[
        "mediapipe>=0.10.9",
        "opencv-python>=4.8.0",
        "pyautogui>=0.9.54",
        "numpy>=1.24.0",
    ],
    extras_require={
        "dev": ["pytest>=7.4.0"],
    },
    entry_points={
        "console_scripts": [
            "gesture-surfers=main:main",
        ],
    },
)

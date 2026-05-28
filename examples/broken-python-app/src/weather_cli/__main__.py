"""Minimal demo CLI used by README Proof fixtures."""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description="Demo weather CLI.")
    parser.add_argument("--version", action="version", version="weather-cli 0.0.0")
    parser.parse_args()
    print("Weather CLI demo")


if __name__ == "__main__":
    main()

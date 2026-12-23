#!/bin/sh
# Download the two public match datasets into data/
set -e
mkdir -p data
git clone --depth 1 https://github.com/0xsimulacra/MLT data/MLT
git clone --depth 1 https://github.com/mpenn114/rss-wimbledon-2025 data/rss-wimbledon-2025

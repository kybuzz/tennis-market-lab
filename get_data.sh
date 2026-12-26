#!/bin/sh
# Download the two public match datasets into data/, at the versions behind the published results
set -e
fetch() {
    git init -q "data/$2"
    git -C "data/$2" fetch -q --depth 1 "https://github.com/$1/$2" "$3"
    git -C "data/$2" checkout -q FETCH_HEAD
}
fetch 0xsimulacra MLT cb2e4002058d75288e0ee09925b6aacb81f4900f
fetch mpenn114 rss-wimbledon-2025 aaea0a02d6b62f37fab2bc2445947b46873dac8b

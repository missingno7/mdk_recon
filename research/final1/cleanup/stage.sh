#!/bin/bash
# Rebuild the staging tree build/k from src/ with every cleanup layer, then the overlay copy build/kf for the port.
#   bash research/final1/cleanup/stage.sh
# Then: python tools/keep.py check --tree build/k ; python tools/keep.py gate --tree build/k
set -e
cd "$(dirname "$0")/../../.."
rm -rf build/k && mkdir -p build/k/src/main && cp -r src/include build/k/inc
# check_connect in its evidence-based form and traverse_free_all_aliens with the PS1 locals: both are exact only
# together with the arena table as a pointer (arena_list.py below)
cp research/final1/cleanup/files/traverse.c build/k/src/main/traverse.c
python -B research/final1/damp/rename.py --tree build/k | tail -1
python -B research/final1/fields/convert.py --tree build/k | tail -1 | cut -c1-90
python -B research/final1/cleanup/markers.py --tree build/k | tail -1
python -B research/final1/fields/uniform.py --tree build/k | head -1
python -B research/final1/cleanup/arena_list.py --tree build/k --member savegame.c | tail -1
rm -rf build/kf/src build/kf/port && mkdir -p build/kf && cp -r src build/kf/src && cp -r port build/kf/port
cp -r build/k/inc/. build/kf/src/include/ && cp -r build/k/src/. build/kf/src/ && cp -r build/k/port/. build/kf/port/

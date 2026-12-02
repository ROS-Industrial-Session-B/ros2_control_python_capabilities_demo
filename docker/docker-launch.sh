#!/bin/sh
set -eu

cd "$(dirname "$0")"

export USERNAME="$(id -un)" USER_UID="$(id -u)" USER_GID="$(id -g)"

trap 'docker compose down' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
docker compose up --build

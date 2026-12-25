#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
case "$(uname -s)" in
  Linux) exec ./setup-ubuntu.sh "$@" ;;
  Darwin) exec ./setup-macbook.sh "$@" ;;
  *) exit 1 ;;
esac

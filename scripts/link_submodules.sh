#!/usr/bin/env bash
set -e

mkdir -p services

git submodule add -f https://github.com/lutfullahsa/Auto-Healing-Pipeline
git submodule add -f https://github.com/lutfullahsa/Shema-Forge
git submodule add -f https://github.com/lutfullahsa/GuardSQL-Enterprise
git submodule add -f https://github.com/lutfullahsa/AgentGate-MCP-Tool
git submodule add -f https://github.com/lutfullahsa/CloudToken-FinOps-Optimizer
git submodule add -f https://github.com/lutfullahsa/Agent-365-FinOps

git submodule update --init --recursive
echo "All 6 repositories linked successfully as read-only submodules under services/."

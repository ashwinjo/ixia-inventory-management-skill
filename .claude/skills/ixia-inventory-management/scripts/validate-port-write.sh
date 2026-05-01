#!/usr/bin/env bash
# validate-port-write.sh
# PreToolUse hook for port-ops-agent.
# Reads JSON from stdin, validates the port write operation is safe.
# Exit 0 = allow, Exit 2 = block (message sent back to Claude via stderr).

set -euo pipefail

INPUT=$(cat)

TOOL_NAME=$(echo "$INPUT" | jq -r '.tool_name // empty')
TOOL_INPUT=$(echo "$INPUT" | jq -r '.tool_input // {}')

IP=$(echo "$TOOL_INPUT"           | jq -r '.ip // empty')
CARD=$(echo "$TOOL_INPUT"         | jq -r '.card_number // empty')
PORT=$(echo "$TOOL_INPUT"         | jq -r '.port_number // empty')

# --- Reachability check (lightweight ping) ---
if [[ -n "$IP" ]]; then
    if ! ping -c 1 -W 2 "$IP" > /dev/null 2>&1; then
        echo "Blocked: Chassis $IP is not reachable via ICMP. Verify connectivity before write operations." >&2
        exit 2
    fi
fi

# --- Parameter completeness ---
if [[ -z "$IP" || -z "$CARD" || -z "$PORT" ]]; then
    echo "Blocked: Missing required parameters. ip=$IP card_number=$CARD port_number=$PORT — all three required." >&2
    exit 2
fi

# --- Card and port range sanity (basic guard) ---
if ! [[ "$CARD" =~ ^[0-9]+$ ]] || [[ "$CARD" -lt 1 ]] || [[ "$CARD" -gt 16 ]]; then
    echo "Blocked: card_number=$CARD out of valid range [1–16]." >&2
    exit 2
fi

if ! [[ "$PORT" =~ ^[0-9]+$ ]] || [[ "$PORT" -lt 1 ]] || [[ "$PORT" -gt 128 ]]; then
    echo "Blocked: port_number=$PORT out of valid range [1–128]." >&2
    exit 2
fi

# --- Reboot-specific guard: require prior confirmation token in env ---
if [[ "$TOOL_NAME" == *"reboot_port"* ]]; then
    if [[ "${IXIA_REBOOT_CONFIRMED:-}" != "1" ]]; then
        echo "Blocked: reboot_port requires explicit user confirmation. Set IXIA_REBOOT_CONFIRMED=1 or re-confirm via the agent before proceeding." >&2
        exit 2
    fi
fi

exit 0

"""
IxOS chassis SSH — two Paramiko patterns:

1) exec_command — single remote command, no PTY. Same idea as: ssh user@chassis 'command'
   Use when your chassis accepts non-interactive exec for that command (verify from your laptop first).

2) invoke_shell + send — scripted CLI session (enter chassis, then show/set/...).
   Fully automated in code (no operator); only the transport is a PTY because many appliances
   expose the CLI only through an interactive shell, not the SSH exec channel.

Depends: paramiko
"""

from __future__ import annotations

import re
import time

import paramiko


ANSI_ESCAPE = re.compile(r"\x1b\[[0-9;]*m")


def strip_ansi(text: str) -> str:
    return ANSI_ESCAPE.sub("", text)


def connect(
    chassis_ip: str,
    username: str,
    password: str,
    *,
    missing_host_key: paramiko.MissingHostKeyPolicy | None = None,
) -> paramiko.SSHClient:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(missing_host_key or paramiko.AutoAddPolicy())
    ssh.connect(chassis_ip, username=username, password=password)
    return ssh


def run_exec_command(
    ssh: paramiko.SSHClient,
    remote_command: str,
    *,
    timeout: float | None = 60.0,
) -> tuple[str, str, int]:
    """
    Non-interactive SSH exec — one remote command string, stdout/stderr/exit status.

    Only works if the chassis sshd runs your command in a context where it is valid (often a real
    shell with -c). If this returns empty output or errors while interactive SSH works, use
    run_shell_sequence instead.
    """
    stdin, stdout, stderr = ssh.exec_command(remote_command, timeout=timeout)
    out_b = stdout.read()
    err_b = stderr.read()
    status = stdout.channel.recv_exit_status()
    return out_b.decode(errors="replace"), err_b.decode(errors="replace"), status


def run_shell_sequence(
    ssh: paramiko.SSHClient,
    commands: list[str],
    *,
    enter_chassis: bool = True,
    prompt_suffix: str = "# ",
    recv_sleep_s: float = 0.05,
    idle_done_s: float = 3.0,
    max_recv_bytes: int = 65536,
) -> str:
    """
    Scripted pseudo-terminal session — no human in the loop.

    Sends each command with a trailing newline, drains output until the prompt appears
    (line ending with prompt_suffix), then sends the next command.
    """
    try:
        chan = ssh.invoke_shell(width=500)
        time.sleep(0.3)
        buf = _drain_until_prompt(chan, "", prompt_suffix, recv_sleep_s, idle_done_s, max_recv_bytes)

        if enter_chassis:
            chan.send("enter chassis\n")
            buf += _drain_until_prompt(chan, "", prompt_suffix, recv_sleep_s, idle_done_s, max_recv_bytes)

        for cmd in commands:
            line = cmd if cmd.endswith("\n") else cmd + "\n"
            chan.send(line)
            buf += _drain_until_prompt(chan, "", prompt_suffix, recv_sleep_s, idle_done_s, max_recv_bytes)

        return buf
    finally:
        ssh.close()


def _drain_until_prompt(
    chan: paramiko.Channel,
    initial: str,
    prompt_suffix: str,
    recv_sleep_s: float,
    idle_done_s: float,
    max_recv_bytes: int,
) -> str:
    buf = initial
    idle = 0.0
    step = recv_sleep_s
    while idle < idle_done_s:
        if chan.recv_ready():
            chunk = chan.recv(max_recv_bytes)
            buf += chunk.decode(errors="replace")
            tail = buf.rstrip()
            if prompt_suffix and (
                tail.endswith(prompt_suffix.rstrip()) or tail.endswith("#")
            ):
                break
            idle = 0.0
        else:
            idle += step
            time.sleep(step)
    return buf


def license_check_via_shell(
    chassis_ip: str,
    username: str,
    password: str,
    operation: str = "get",
) -> str:
    """Example: license-check using scripted shell (matches legacy behavior intent)."""
    ssh = connect(chassis_ip, username, password)
    if operation.lower() == "get":
        raw = run_shell_sequence(ssh, ["show license-check"])
    elif operation.lower() in ("enable", "disable"):
        raw = run_shell_sequence(ssh, [f"set license-check {operation.lower()}"])
    else:
        ssh.close()
        raise ValueError("operation must be get, enable, or disable")
    lines = [ln.strip() for ln in strip_ansi(raw).replace("\r\n", "\n").splitlines() if ln.strip()]
    for line in lines:
        if "license-check" in line.lower() or line.startswith("License"):
            return line
    return strip_ansi(raw).strip()


# --- Optional: try exec first (e.g. if your image wires CLI to sshd exec) -------------------------

def license_check_try_exec_then_shell(
    chassis_ip: str,
    username: str,
    password: str,
    *,
    exec_command_line: str | None = None,
) -> str:
    """
    If exec_command_line is set (e.g. a shell one-liner that feeds the CLI), try exec first.
    Otherwise use shell sequence only.

    Default None because IxOS commonly requires enter chassis + show in a PTY session.
    """
    if exec_command_line:
        ssh = connect(chassis_ip, username, password)
        try:
            out, _, status = run_exec_command(ssh, exec_command_line)
            if status == 0 and out.strip():
                return strip_ansi(out.strip())
        finally:
            ssh.close()
    return license_check_via_shell(chassis_ip, username, password, "get")


if __name__ == "__main__":
    import os
    import sys

    ip = os.environ.get("IXIA_CHASSIS_IP", "")
    user = os.environ.get("IXIA_USERNAME", "")
    pw = os.environ.get("IXIA_PASSWORD", "")
    if not all([ip, user, pw]):
        print("Set IXIA_CHASSIS_IP, IXIA_USERNAME, IXIA_PASSWORD", file=sys.stderr)
        sys.exit(2)
    print(license_check_via_shell(ip, user, pw, "get"))

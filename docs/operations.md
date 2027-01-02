# Operations record: collecting the data

**Historical, kept as a record.** Collection completed on 2026-08-25 and nothing
here needs re-running to check the papers. It is retained because the failure
modes below cost days to diagnose and are not documented anywhere else. Until
2 January 2027 this text was a section of the README; it was moved here unchanged
apart from headings, links and references to the README itself. The order of the
collection steps is in [`review_archive_readme.md`](../tools/review_archive_readme.md),
section "Collect the prices".

## Launching a fetch that lasts for days

Both passes take hours to days against the real universe, so launch them
**detached from whatever shell started them** — a fetch parented to an
interactive session dies with that session, silently and with nothing in the
log but an abrupt stop mid-request (observed 2026-07-28: seven hours of work
ended with no traceback, no error line, no summary). On Windows:

```powershell
Start-Process -FilePath .\.venv\Scripts\kmt.exe `
  -ArgumentList 'fetch','pass1','--max-series','0','--panel-quote-window','r2',
                '--panel-quote-close-from','2025-05-01','--panel-quote-close-to','2025-12-31' `
  -WorkingDirectory (Get-Location) -WindowStyle Hidden `
  -RedirectStandardError data\logs\pass1.log -RedirectStandardOutput data\logs\pass1.out.log
```

Nothing is lost when a run does die: every phase is resumable from its own
checkpoint, and the panel/quote phase's resume predicate is `ticker NOT IN
quotes` — the row `fetch_closing_quote` writes last, after the panel rows.

**`Start-Process` detaches from the shell, not from the job object, and on
some hosts that is the difference that matters.** Where the shell runs inside
a service that keeps its descendants in a Windows *job object*, every
collector launched from it dies when that service restarts — orphaned rather
than parented, so tracing the parent chain shows nothing to blame. Observed
here on 2026-08-18 16:20:29 and again on 2026-08-19 10:26:03, both times with
the machine awake, no traceback, no exit summary, and the log stopping
mid-request within seconds of the service's own "stopped" line. The
diagnostic that identifies it: the collector's last log timestamp matches a
service-restart entry in the Windows Application log to the second, while the
System log shows no sleep, no reboot, and no bugcheck.

Creating the process from *outside* the job is the fix, and there are two
routes. Task Scheduler works — the Task Scheduler service creates the
process, so it never joins the caller's job — and is the mechanism the
scheduled-task section below is about. The cheaper-looking route, WMI
(`Win32_Process.Create` via `WmiPrvSE`), **was tried and does not work**:
[`tools/launch_detached.cmd`](../tools/launch_detached.cmd) keeps the attempt and
its failure. The process is created successfully (`ReturnValue=0`) and then
dies within seconds, leaving a literal `^C` as the last byte of its log — the
WMI-created `cmd.exe` is given a console that immediately closes and delivers
a Ctrl+C. Do not spend the afternoon on it twice.

## When a fetch is finished

**Do not treat `eligible == quoted` as "no work left".** The README said so
until 2026-08-01, on the reasoning that the quote row is written *always*, even
when no quote is retrievable. It is not written when the fetch raises before
reaching it: 32 markets (`KXMLBMENTION-25OCT25-*`) return 404 permanently from
Kalshi, so the count stops short of eligible **forever**. A watchdog keying on
that equality calls a clean finish a crash and restarts a completed phase —
which is exactly what happened, at 103,809 of 103,841.

The reliable completion signal is the collector's own clean return: it prints a
stats JSON to stdout on success and nothing on a crash, and that JSON carries
`markets_failed` (32 here) so the residue is reported rather than inferred.
Useful properties for anything supervising a run:

- a stalled log is a hang — the process tree is `kmt.exe → python.exe →
  python.exe`, so a wedged worker can leave the top-level process alive;
- **but a supervisor on a Modern Standby host sleeps too**, so before calling
  a stale log a hang it must check whether *it* was suspended (compare its own
  tick duration against the interval). Otherwise every host sleep is reported
  as a collector hang and kills a healthy process;
- and read staleness from the log's **last line**, not its `LastWriteTime`.
  Windows updates the directory entry of a file held open for writing lazily,
  so the timestamp can sit frozen for hours while the file grows — 19
  consecutive false "possible hang" alerts came from trusting it, against a
  collector running at full rate.

## Sleep, reboots and crashes

**A fetch does not survive a reboot on its own.** `keep_system_awake` defers
*idle* sleep and held for six days unbroken; it cannot override a sleep the
user or a policy initiates, and it cannot survive a restart at all. Twice
observed, and the two have different causes worth telling apart:

- **2026-08-06/07, sleep then reboot.** The host entered connected standby at
  20:35 (Kernel-Power 506), the frozen collector wrote its last line at 20:53,
  Windows initiated a shutdown transition at 02:30 (Kernel-Power 109) and
  rebooted at 02:33 — after which the collector simply did not exist.
  **Fourteen hours** passed before anyone noticed.
- **2026-08-09, hardware crash.** Bugcheck `0x124`
  (`WHEA_UNCORRECTABLE_ERROR`) at 16:47 under sustained load, with
  `SleepInProgress=0` — not a standby event at all. Dump creation failed
  (`volmgr` 161), so there is no minidump; Windows ran its own memory
  diagnostic on the next boot and found no errors. Two earlier minidumps sit in
  `C:\Windows\Minidump` (2026-07-05, 2026-07-28), making this the third crash
  in five weeks on a machine that has eight more days of continuous fetching
  ahead of it. **Thirty-five minutes** lost, only because someone was watching.

Neither cost any data — every phase is checkpointed, and the SQLite store is
WAL with `synchronous=FULL`, so an abrupt power loss can drop the last
uncommitted transaction but cannot corrupt the file. That was verified after
the 2026-08-09 crash rather than assumed: `quick_check`, `foreign_key_check`
and a full `integrity_check` all returned `ok` on the 6.5 GB database.

## Restarting a dead collector: `tools/autostart_fetch.ps1`

[`tools/autostart_fetch.ps1`](../tools/autostart_fetch.ps1) is the guarded
restart, driven by
[`data/autostart_fetch.json`](../data/autostart_fetch.json). It is **deliberately
not registered as a scheduled task** — see "Why it is not scheduled" below — so
it is a one-command manual restart:

```powershell
powershell -ExecutionPolicy Bypass -File tools\autostart_fetch.ps1             # restart if dead
powershell -ExecutionPolicy Bypass -File tools\autostart_fetch.ps1 -WhatIfOnly # say what it would do, change nothing
```

It only ever *starts* a collector — it never stops, kills or supervises one.
That restraint is deliberate: the one previous supervisor killed a healthy
fifteen-hour run on stale state, and a zombie copy of it later restarted the
collector unnoticed and collided with the live process on SQLite "database is
locked". Four safeguards:

| Safeguard | Answers |
|---|---|
| Single-instance guard (exits if any `kmt` is alive) | a manual launch and a scheduled firing both holding the database |
| Relaunch brake (default 10 min between starts) | a collector dying instantly on a bad argument becoming a hot loop against Kalshi's API |
| `"enabled": false` kill switch | stopping it without touching the task registration |
| Audit line on **every** firing, including no-ops, in `data/logs/autostart.log` | a restart happening behind the operator's back, which is what made the zombie watchdog expensive to diagnose |

The command lives in the JSON, not the task, because the phase being collected
changes over the project's life. **The config is not self-updating**: when a
phase finishes, point `args` at the next one or set `"enabled": false`. A stale
config relaunches a phase with no work left — harmless, since it exits after a
database query without touching the API, but pointless.

## Why it is not scheduled

It *was*, briefly, on 2026-08-09, as `KalshiMT-AutostartFetch` with an at-logon
trigger and a 15-minute standing heartbeat. It worked — the guard fired
correctly, the audit trail recorded every firing, and the collector was never
touched — and it was **unregistered within the hour because it flashed a
console window on the desktop every fifteen minutes**. On an interactive
desktop that is not a cosmetic detail; it makes the machine unusable, and a
supervisor nobody can stand to leave running is not a supervisor.

The cause is that an unelevated registration forces `LogonType Interactive`,
which runs the action in the user's own session, and `powershell.exe` there
gets a console — `-WindowStyle Hidden` suppresses the window's *contents*, not
the brief `conhost` allocation. Two ways to fix it properly, neither applied
because both are the operator's call:

1. **Elevated, no window ever.** An `S4U` principal runs the action in session
   0, where there is no desktop to flash on, and additionally allows an
   at-startup trigger — which also closes the one case the interactive version
   never covered, the unattended 02:33 reboot with nobody logging in
   (2026-08-06/07 exactly). Needs an **administrator** shell; attempted
   unelevated on 2026-08-09 and refused with `Access is denied`.

   ```powershell
   $a = New-ScheduledTaskAction -Execute 'powershell.exe' -WorkingDirectory 'D:\Papers\Kalshi replication lab' `
        -Argument '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "D:\Papers\Kalshi replication lab\tools\autostart_fetch.ps1"'
   $t = @((New-ScheduledTaskTrigger -AtStartup),
          (New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"))
   $t[0].Repetition = (New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 15)).Repetition
   $p = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType S4U -RunLevel Limited
   Register-ScheduledTask -TaskName KalshiMT-AutostartFetch -Action $a -Trigger $t -Principal $p -Force
   ```

2. **Unelevated, hidden via a `wscript` shim.** `wscript.exe` running a
   one-line `.vbs` that calls `WshShell.Run(cmd, 0, False)` starts the
   PowerShell with no console at all, so an interactive-logon task stays
   silent. Cheaper to set up, but still cannot provide an at-startup trigger.

Note the trap either version must avoid: a logon trigger's *repetition cycle
starts at the next logon*, so a task registered mid-session shows an empty
`NextRunTime` and never repeats. It would cover the reboot case and silently
not the crash case. The heartbeat has to ride on its own standing trigger,
which is why the snippet above sets `$t[0].Repetition` explicitly.

## Advancing to the next phase: `tools/watch_and_advance.ps1`

A collection phase that finishes at 3am should not wait until morning for the
next one to start. [`tools/watch_and_advance.ps1`](../tools/watch_and_advance.ps1)
polls for a **clean** finish of the Pass 1 quote fetch, repoints
`data/autostart_fetch.json` at Pass 2, and starts it.

It detects completion by the collector's own clean return — a stats JSON on
stdout — and **not** by `quoted == eligible`, which can stay false forever
because some markets 404 permanently (see above). Three branches, and the
third is why it is worth leaving running overnight:

| Observed | Action |
|---|---|
| `kmt` alive | keep waiting |
| gone, `.out.log` non-empty | clean finish → repoint config, start Pass 2 |
| gone, `.out.log` empty | it died → relaunch Pass 1 |

Like the restart script, it only ever *starts* processes — every launch goes
through `autostart_fetch.ps1` and inherits its guard, brake and audit trail —
and it stops at Pass 2 on purpose. `kmt build` / `kmt r1` / `kmt r2` are
analysis, they write the locked R2 artifact, and per
[`docs/analysis_plan.md`](analysis_plan.md) that lock is a deliberate act
rather than something a timer performs unattended.

```powershell
powershell -ExecutionPolicy Bypass -File tools\watch_and_advance.ps1 -DryRun  # decide nothing, report what it would do
powershell -ExecutionPolicy Bypass -File tools\watch_and_advance.ps1          # for real; progress in data/logs/watch_advance.log
```

It shares the fragility it exists to cover: running inside the session's job
object, a Claude VM Service restart kills the watcher too. Collection is
unaffected if that happens — just start it again.

Two further mitigations remain operator-side because they change system state rather
than this program's behaviour: disable standby for the duration
(`powercfg /change standby-timeout-ac 0`), and check that Windows Update is not
configured to restart unattended overnight.

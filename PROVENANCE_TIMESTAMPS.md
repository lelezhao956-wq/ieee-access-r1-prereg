# Provenance timestamps: lock commit vs. provider-generated response times

Git commit times can be set by the committer. The `created` field in each chat-completion response is not: DeepSeek
and Alibaba Cloud Bailian (Qwen) generate it on the server. This file compares the two.

## Lock commit

| Item | Value | Source |
|---|---|---|
| Lock commit | `865a5ce036a30872df64bc7641384d4b40da1ca2` | `git log` |
| Committer date (set by the client, so not independent evidence) | 2026-11-27T21:27:42Z | `gh api repos/{owner}/ieee-access-r1-prereg/commits` |
| **Push time (recorded by GitHub)** | **2026-11-27T21:27:49Z** | `gh api repos/{owner}/ieee-access-r1-prereg/activity`: `branch_creation`, `after = 865a5ce…`, `timestamp 2026-11-27T21:27:49Z`; the repository's `pushed_at` has the same value |
| Lock-manifest generation time (written inside the file) | 2026-11-27T21:27:23Z | first line of `FROZEN_CONFIG_R1/LOCK_MANIFEST.txt` |
| SHA-256 of `FROZEN_CONFIG_R1/LOCK_MANIFEST.txt` | `53001a3d95fdabc34c477504f1e05db849b753e6a6faae6d7e124a23f185f106` | `shasum -a 256` |

## First full-run call per provider

The table below is computed from every `EXP_*/raw_response/*.json`, field `main_call.response_envelope.created`
(Unix seconds, server-generated).

| Provider | Full-run calls with `created` | Earliest `created` (UTC) | Latest `created` (UTC) | Earliest call: file, response `id` | Seconds after the push |
|---|---|---|---|---|---|
| DeepSeek (`deepseek-flash`) | 51,530 | **2026-11-27T21:28:06Z** (1795814886) | 2026-11-27T23:14:02Z | `EXP_A_main_ablation/raw_response/S1179__four_d_full__run2__T0.7.json`, `62bd9f37-3a82-4948-89c6-48c074a65f01`, system_fingerprint `bc19ba97cbe016479903222bb1578db6` | +17 |
| Qwen (`qwen-plus-2025-12-01`) | 4,748 | **2026-11-27T21:28:07Z** (1795814887) | 2026-11-27T23:14:24Z | `EXP_Q_qwen/raw_response/S1595__four_d_full__run1__T0.7.json`, `chatcmpl-d737665d-a4d9-9d56-b655-6386434eabbf` | +18 |

The client-side send time of the first full-run request was 2026-11-27T21:28:05.858Z (`main_call.request_sent_utc`),
which is consistent with the server times.

The four Qwen combinations blocked by content moderation have no `created` field. They are listed in
`RUN_MISSING_COMBINATIONS.csv`.

## Per experiment

| Folder | Provider | Calls with `created` | Earliest `created` | Latest `created` |
|---|---|---|---|---|
| EXP_A_main_ablation | DeepSeek | 22,176 | 21:28:06Z | 23:14:02Z |
| EXP_B_valid_run3 | DeepSeek | 1,200 | 21:28:31Z | 23:13:23Z |
| EXP_C_dev_calibration | DeepSeek | 1,200 | 21:28:18Z | 23:13:50Z |
| EXP_D_filler | DeepSeek | 12,672 | 21:28:06Z | 23:14:02Z |
| EXP_E_gemba | DeepSeek | 2,084 | 21:28:09Z | 23:13:59Z |
| EXP_F_temp0 | DeepSeek | 5,052 | 21:28:07Z | 23:14:01Z |
| EXP_G_wronglabel | DeepSeek | 2,394 | 21:28:08Z | 23:13:57Z |
| EXP_H_english_prompt | DeepSeek | 4,752 | 21:28:06Z | 23:14:00Z |
| EXP_Q_qwen | Qwen | 4,748 | 21:28:07Z | 23:14:24Z |
| *VERIFY (2 calls, before the lock by design)* | DeepSeek / Qwen | 1 / 1 | 21:23:42Z / 21:23:43Z | — |
| *PILOT (600 calls, before the lock by design)* | DeepSeek / Qwen | 540 / 60 | 21:24:16Z / 21:24:18Z | 21:25:17Z / 21:26:20Z |

All times are on 2026-11-27.

The verification calls and the pilot run come before the lock **by design**. In the protocol order, the pilot is
completed, its pass criteria are checked (`PILOT/PILOT_REPORT.md`), and only then is the configuration frozen and
the full run started. The pilot results are reported only as pilot checks and are not used in any endpoint.

## Conclusion

Every full-scale evaluation (56,278 completed combinations) has a server-generated response time **later than**
the GitHub push time of the lock commit, 2026-11-27T21:27:49Z. The earliest such time is 21:28:06Z (DeepSeek) and
21:28:07Z (Qwen).

`created` has one-second resolution. Within that resolution, the margin is 17 s for DeepSeek and 18 s for Qwen.

How these numbers were computed: `40_GitHub仓库/build/build_release.py` in the authors' working copy. The same
computation can be repeated from the published JSON files.

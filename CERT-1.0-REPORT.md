# eolnorm 1.0.0 certification report

Reviewed revision: `3bdcd4a79a8e84fe88955a8857fc1e771a8a4fb2`. The release archives do not include this report.

## Final scorecard

| Item | Result | Evidence |
| --- | --- | --- |
| 1 | PASS | Twelve public names, four aliases and nine callable signatures and defaults match PyPI 0.2.0. The installed upgrade preserved the tested pickles and results. |
| 2 | PASS | The exact export list resolves from `eolnorm`; public examples import from that package. |
| 3 | PASS | 18 doctests, five README examples, four GUIDE examples and both installed CLI entry paths. |
| 4 | PASS | Strict mypy passed on the source and tests; the wheel ships `py.typed`. |
| 5 | PASS | Fixed validation errors do not echo caller values or custom type labels. Standard filesystem and decoding exception fields are documented separately. |
| 6 | PASS | 374 collected tests cover public text, bytes, streaming, binary detection, filesystem behavior and the installed command. |
| 7 | PASS | Eight fresh pinned references; comparisons with real Git, CPython, Unicode and eolify. |
| 8 | PASS | Three clean installs outside the checkout: the wheel, actual PyPI 0.2.0 followed by the wheel, and an sdist rebuild. Tested both launchers. |
| 9 | PASS | 2,400 seeded stream cases, linear scaling checks, diagnostics and atomic-write checks with injected I/O failures. |
| 10 | PASS | The same 374 tests were collected on seven native Windows interpreters and Ubuntu 3.14.4 under WSL. Only platform-specific cases were skipped. |
| 11 | PASS | Both native release archives passed strict Twine. The README and GUIDE describe the exact comparison domains and exceptions. |
| 12 | PASS | Dated 1.0.0 changelog records deliberate behavior changes from 0.2.0. |
| 13 | PASS | Version 1.0.0, Production/Stable, Python 3.10 to 3.14, MIT metadata, project links and no runtime dependencies. |
| 14 | PASS | 18 wheel RECORD entries; 54 regular sdist files, including 53 exact tracked blobs and generated package metadata. License and typing marker included. |
| 15 | PASS | Ruff format and lint, strict mypy and pytest passed separately. |
| 16 | PASS | The independent reviewer checked the same 374 test identities across eight installed runs, twenty restored mutations, both archives, the documented comparisons and the final Ubuntu command-line behavior. No findings remain. |
| 17 | Ready | Release branch `release/1.0.0`; repository checks clean. Merge and distribution are recorded separately. |
| 18 | PASS | 20 deliberate changes each failed a named shipped contract; baseline and restoration passed. |
| 19 | PASS | Five independent lenses checked the same revision; see below. |

## Interpreter results

| Platform and CPython | Passed | Skipped | Time | Clean install, PyPI upgrade and installed CLI |
| --- | ---: | ---: | ---: | --- |
| Windows 3.10.19 | 370 | 4 | 45.91 s | PASS |
| Windows 3.11.9 | 370 | 4 | 47.12 s | PASS |
| Windows 3.12.12 | 371 | 3 | 44.99 s | PASS |
| Windows 3.13.2 | 371 | 3 | 44.48 s | PASS |
| Windows 3.13.17 | 371 | 3 | 39.18 s | PASS |
| Windows 3.14.2 | 371 | 3 | 38.69 s | PASS |
| Windows 3.14.2t (GIL disabled) | 371 | 3 | 68.38 s | PASS |
| Ubuntu WSL 3.14.4 | 374 | 0 | 18.04 s | PASS |

Windows skips the three POSIX cases for file mode bits, FIFOs and control characters in filenames. Windows 3.10 and 3.11 also skip the Python-level buffer protocol case introduced by PEP 688 in 3.12. Ubuntu ran all 374. The Windows free-threaded interpreter had its GIL disabled after importing the installed wheel and pytest.

## Independent checks

| Lens | Result | Evidence |
| --- | --- | --- |
| A | PASS | Twelve exports, four aliases, nine signatures/defaults and 1,560 external comparisons; actual upgrade, saved report and pending-CR stream pickles, 27 examples and 12 CLI probes. |
| B | PASS | Eight fresh references, Unicode mandatory breaks and CPython splitlines, 480 seeded CPython comparisons, 480 eolify comparisons, 84 Git conversions and 31 fresh-path Git auto cases. |
| C | PASS | 2,400 seeded stream cases, 15 diagnostic checks, six BOM checks, atomic I/O controls and 17 Ubuntu CLI checks. Eightfold input took 8.86 times as long in batch and 7.99 times as long streaming. |
| D | PASS | Three fresh installs, real no-cache upgrade with matched baseline hash, identical sdist rebuild, both launchers and independent matrix audit. |
| E | PASS | 14 independent functional mutations detected, including LF-target bytes lone CR and help/version written to the wrong stream. All 21 selected controls passed before and after without skips, and 12 source hashes matched after each restoration. |

## Build and installation

- Wheel: `01e4239cbd2f23edd77ddaed58038dd232a9c73e4fba507f7c4914edbd99f7a8`.
- Source archive: `26d5171a70901fdaeef68a9d9dd0ffd67018be6ee33514af825a31661813a580`.
- Real PyPI 0.2.0 wheel: `90febd496a17c34fc2eb04a3d840a1aee0bb6202ca324c1bae312465b64d4e32`.

The public wheel was downloaded without the cache, verified by hash, and
removed by an upgrade to the audited 1.0.0 wheel. Both installed launchers and
the application API ran from outside the checkout. The native Windows sdist
rebuilt to the audited wheel digest. Ubuntu produced a byte-identical sdist. Its wheel has the same 18 member contents and differs only in the ZIP central-directory host bytes. The Ubuntu wheel SHA-256 is `af2ca95d706d294e9af9cc606c8c024f56c0450d2cfc8e5b03b16a10b838f49c`.

## Deliberate mutations (item 18)

Each change was applied and restored separately. The test in each row failed
with the change in place. The selected tests passed before and after the replay.

| ID | Deliberate bug | Contract that failed |
| --- | --- | --- |
| M01 | ignore a NUL inside text | `tests/test_binary.py::test_a_nul_byte_anywhere_is_binary` |
| M02 | halve the binary ratio | `tests/test_binary.py::test_one_control_byte_per_128_printable_is_the_limit` |
| M03 | forgive control-Z at the wrong end | `tests/test_binary.py::test_a_final_ctrl_z_is_forgiven` |
| M04 | swap the UTF-32 byte order | `tests/test_files.py::test_a_byte_order_mark_picks_the_codec_and_is_kept` |
| M05 | discard the bytes keep-lone-CR flag | `tests/test_eol.py::test_keep_lone_cr_converts_only_real_endings` |
| M06 | keep a final CR buffered | `tests/test_stream.py::test_final_releases_a_held_cr` |
| M07 | return the mutable counter | `tests/test_stream.py::test_counts_property_is_a_copy` |
| M08 | bypass the binary rule after a BOM | `tests/test_files_rules.py::test_a_utf8_mark_does_not_skip_the_binary_check` |
| M09 | rewrite bytes with a lossy codec | `tests/test_files_rules.py::test_normalize_file_refuses_a_codec_that_does_not_give_back_the_bytes` |
| M10 | report offsets without the BOM | `tests/test_files_rules.py::test_decoding_error_positions_count_from_the_start_of_the_file` |
| M11 | write during a dry run | `tests/test_cli.py::test_check_exits_one_and_writes_nothing` |
| M12 | rewrite untouched bytes | `tests/test_atomic.py::test_an_unchanged_file_is_not_rewritten` |
| M13 | echo rejected options | `tests/test_diagnostics.py::test_style_boundary_and_codec_values_are_not_echoed` |
| M14 | expose a caller-defined type name | `tests/test_diagnostics.py::test_user_defined_type_names_are_not_echoed` |
| M15 | echo a codec name in the console | `tests/test_errors.py::test_codecs_that_are_not_text_encodings_are_refused` |
| M16 | echo unknown arguments | `tests/test_diagnostics.py::test_cli_argument_errors_do_not_echo_the_value` |
| M17 | restore argparse automatic color probing | `tests/test_cli_streams.py::test_a_closed_stream_object_counts_as_a_reader_that_left` |
| M18 | send help or version to argparse's unprotected writer | `tests/test_diagnostics.py::test_info_on_a_closed_output_is_quiet` |
| M19 | discard a genuine info-stream write failure | `tests/test_diagnostics.py::test_another_info_write_failure_reports_exit_two` |
| M20 | print usage directly on closed standard error | `tests/test_diagnostics.py::test_usage_when_standard_error_is_closed_keeps_status` |

M17 was verified on Ubuntu 3.14.4, where the formatter regression is observable.

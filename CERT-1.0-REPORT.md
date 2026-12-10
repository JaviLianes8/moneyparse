# moneyparse 1.0.0 certification report

Reviewed revision: `450513f5bda6fcdb54c09b6b22994686c30cdfc2`. This report is not shipped in either distribution.

## Final scorecard

| Item | Result | Evidence |
| --- | --- | --- |
| 1 | PASS | Compared the installed 0.2.0 and 1.0.0 APIs. The 22 public names and recorded signatures are stable; deliberate changes are recorded in the changelog. |
| 2 | PASS | All declared exports resolve from `moneyparse`. The guide examples use public imports. |
| 3 | PASS | Ran 31 doctests, six README and guide examples, and three declared signatures. |
| 4 | PASS | Strict mypy passed and the wheel ships `py.typed`. |
| 5 | PASS | Typed, bounded diagnostics and preserved exception fields. Invalid input is not repeated in errors; a failing stream does not redirect output. |
| 6 | PASS | Verified parsing, formatting, currency and locale lookup, exact minor-unit arithmetic, allocations, and the CLI contracts. |
| 7 | PASS | Compared all 178 currency records with the pinned SIX List One snapshot dated 2026-09-17. Reviewed three locales independently against Unicode CLDR 48.2.3. Strict minor-unit validation and locale selection are library policies. |
| 8 | PASS | Upgraded from public PyPI 0.2.0 using the exact wheel and installed it in a separate clean environment; both entry points and pip check passed. |
| 9 | PASS | Seeded synthetic cases, exact character offsets, malformed UTF-8, numeric bounds, and Windows and Ubuntu stream checks. |
| 10 | PASS | Eight local Windows interpreters, a separate Windows 3.14.2 run, and Ubuntu 3.14.4 verified. |
| 11 | PASS | Strict Twine passed on both archives; examples and package links checked. |
| 12 | PASS | Dated 1.0.0 notes explain return contracts, bounded diagnostics, input offsets, and CLI errors on required streams. |
| 13 | PASS | Stable classifier, supported Python classifiers, license and Unicode notice, project links, and no runtime dependencies. |
| 14 | PASS | Inspected 26 wheel entries and 47 sdist members, including Git bytes, RECORD, both notices, typing marker and console entry point. |
| 15 | PASS | Ruff format and lint, strict mypy and all supported interpreter pytest runs passed. |
| 16 | PASS | The independent reviewer verified the exact archives, repeated the version and stream cases, and checked every pre-merge requirement. |
| 17 | Ready | The release branch derives from main. The merge and official registry check are recorded separately. |
| 18 | PASS | The test suite detected all 12 author mutations and all 12 independent mutations. |
| 19 | PASS | All five independent reviewers converged on the final candidate. |

## Interpreter results

| CPython | Passed | Skipped |
| --- | ---: | ---: |
| Windows 3.10.19 | 679 | 2 |
| Windows 3.11.9 | 679 | 2 |
| Windows 3.11.11 (Blender) | 679 | 2 |
| Windows 3.12.12 | 679 | 2 |
| Windows 3.13.2 | 679 | 2 |
| Windows 3.13.17 | 679 | 2 |
| Windows 3.14.2 | 679 | 2 |
| Windows 3.14.2t (GIL disabled) | 679 | 2 |
| Windows 3.14.2 (separate host) | 679 | 2 |
| Ubuntu 3.14.4 (WSL) | 681 | 0 |

The two Windows skips need POSIX behavior and ran on Ubuntu. Local installation and upgrade checks were run with each interpreter's rebuild from the reviewed source. The independent clean installation and upgrade exercised the exact frozen wheel in a separate Windows 3.14.2 environment.

## Distribution

- Wheel SHA-256: `75f9ec17312be96963c33db2081d4abf07443fa827cf3a7388150a5b0b3f4941`.
- Sdist SHA-256: `8e9a2871ca5dc1d275fe7f2d497395bdf80fcbcc267a5beb99ab7c4761d5f536`.

## Independent reviews

- A, Public API and docs: 22 public names, examples, compatibility with 0.2.0 and the documented stream behavior; all seven accepted version spellings verified.
- B, References: 178 ISO records and synthetic amounts, 165 excess-precision rejections, and three locale comparisons. Library formatting and CLI policies are not treated as ISO requirements.
- C, Robustness: Windows and Ubuntu process and stream checks, 500 synthetic amount and offset cases, Decimal context and input/output limits.
- D, Distribution: every archive member, metadata, notices, both CLI entry points, a clean install and a real upgrade.
- E, Mutation: ten arithmetic, format, precision, offset and CLI regressions, plus two independent version output regressions. All 12 failed a named assertion; baseline and restored runs passed.

## Author mutation evidence

| Isolated change | First failing check |
| --- | --- |
| Subtract on addition | `test_docstring_examples[moneyparse._money]` |
| Add on subtraction | `test_arithmetic_is_exact` |
| Add instead of multiply | `test_docstring_examples[moneyparse._money]` |
| Ignore negation | `test_arithmetic_is_exact` |
| Ignore absolute value | `test_arithmetic_is_exact` |
| Invert the truth value | `test_arithmetic_is_exact` |
| Drop negative allocation sign | `test_allocate_never_loses_a_cent` |
| Skip cross-currency check | `test_docstring_examples[moneyparse._errors]` |
| Skip minor-unit fit check | `test_docstring_examples[moneyparse._errors]` |
| Use rounded conversion from minor units | `test_from_minor_refuses_to_drop_the_last_cent` |
| Always select the same decimal and grouping symbols | `test_typed_strings_mean_what_people_mean` |
| Pad currency numbers to four digits | `test_currency` |

The independent round detected changing half-even rounding, allocation, magnitude and strict precision; altering CLI error and exit handling; changing ties, minor scales, grouping and offsets; and dropping the unavailable-output guard or sending the version to the wrong stream.
# R05 native presentation — renderer diagnosis

Date: 2026-12-01. Scope: independently try opening/rendering `R05-native.pptx` against the known pipeline fragment; distinguish LibreOffice startup failure from PPTX-specific failure. No shared deck or Drive files were changed.

## Result

The rendering failure reproduces on three different inputs: the 35-slide R05 deck, the known pipeline fragment, and the actual original template. Every isolated-profile LibreOffice conversion exited `134` with no PDF created. A fourth run forced `SAL_USE_VCLPLUGIN=svp` on the pipeline fragment and also exited `134`.

| Input | SHA-256 | Result |
|---|---|---|
| `docs/slides/ASTRA-CT-working/R05-native.pptx` | `b6e0be7d92bfa8443c1a22a30477bbdc650013416217f5121c671f3217779134` | `soffice --headless --convert-to pdf`, fresh private profile; exit 134, no PDF |
| `docs/slides/ASTRA-CT-pipeline-development/pipeline-fragment.pptx` | `63fd19ce112a905c159b6413991a59e79ffbd1604cb90883d5ba45d065838295` | Same fresh-profile conversion; exit 134, no PDF |
| `/Users/huynguyen/Downloads/astra-ct-template.pptx` | `f2be5b8b838678863d198e81d96eaab643af97f23a177145655e1a3a077a70c1` | Same fresh-profile conversion; exit 134, no PDF |
| Pipeline fragment, forced `SAL_USE_VCLPLUGIN=svp` | same as above | exit 134, no PDF |

Each normal conversion used its own newly created `/private/tmp/astra-r05-diag-*/profile` and output folder. I did not use or alter `/private/tmp/astra-ct-r04-lo`, the profile root was testing.

## Crash evidence

macOS crash reports for the simultaneous deck/fragment/template attempt were written at `10:32:22` and `10:32:44 +0700`. Each records LibreOffice `26.2.5.2`, `EXC_CRASH` / `SIGABRT`, termination code 6 (`Abort trap: 6`). The faulting-thread frames are:

```text
__pthread_kill → pthread_kill → abort
→ ___RegisterApplication_block_invoke → _RegisterApplication
→ _NSInitializeAppContext → NSApplication sharedApplication
→ create_SalInstance
```

The crash occurs while the macOS AppKit menu-bar/application context initializes, before LibreOffice opens or parses an Office document. The same process failure on the original template and independently built fragment means this test does **not** identify an R05-specific PPTX rendering defect. It cannot prove R05 will render correctly in an operating Office process; use root's already known-good profile/session or another working renderer for that check.

## Independent PPTX/package inspection

The same Python environment used by the native-composition pipeline opened both R05 and the pipeline control:

| File | Readback |
|---|---|
| R05 native | 35 slides, 1,289 shapes, 35 slides with notes |
| Pipeline fragment | 11 slides, 650 shapes, 11 slides with notes |

Additional ZIP/OOXML validation on R05 found 199 unique package entries, valid ZIP CRCs, 186 XML/relationship parts that parse, and 90 `.rels` parts with all internal targets resolving. No duplicate entry, malformed XML, or dangling internal relationship was found. The pipeline fragment had 94 unique entries, 84 XML/relationship parts parsed and 39 relationship parts checked, with no such issues. R05 retains all 35 slide parts and notes.

I read `docs/slides/ASTRA-CT-working/compose_native.py`: it starts from the supplied native template; adds slides using matching template layouts; clones slide shapes, relationships, related package parts, backgrounds and speaker notes; remaps relationship IDs; then reads the saved file back. I found no obvious part-name collision or relationship-map defect in this path. The package-wide checks above corroborate the remapping structure. They are not a visual fidelity test.

## Alternate renderer attempt and limits

Microsoft PowerPoint's app bundle and a Mach-O binary are present, but Launch Services refused to open it: `kLSNoExecutableErr` (`open -a /Applications/Microsoft\ PowerPoint.app`), and AppleScript could not acquire the app. Quick Look could not initialize under this tool environment. Thus no independent native visual rendering succeeded in this session. No temporary PDF or image was produced; the only PDF used as historical context is the existing `/private/tmp/astra-ct-r04/R04-pending.pdf`, which this test did not modify.

**Diagnosis:** the observed R05 conversion failure is explained by the current LibreOffice/macOS startup abort shared by unrelated valid PPTX files. The R05 package is structurally readable and internally linked. R05-specific visual correctness remains unverified here; this result is not a release/render pass.

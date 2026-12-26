# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project uses data based versioning. So a release will be tagged `vYYYY.MM.DD`.

Past versions adhered to a modified version of [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
These geometry releases were tagged as `Descriptive_tag_v_X.Y.Z`.

## [Unreleased]

### Added
- Added an external muon system around SAND: two 800 x 843.5 x 0.5 cm scintillator planes, `TaggerFar` upstream and `CatcherFar` downstream, in a new `volMuonSystem` mother volume (union of one air box per plane, so it does not enclose `volSAND`). New targets `only_SAND_DRIFT_MuonSystem.gdml` and `only_SAND_STT_Complete_MuonSystem.gdml`, the same as `only_SAND_DRIFT.gdml` and `only_SAND_STT_Complete.gdml` plus the muon system, and `only_SAND_STT1_MuonSystem.gdml`, with the STT1 tracker of `SAND_opt3_STT1.gdml`.

### Fixed
- Fixed the composition of `Kapton` (hydrogen was missing), `polycarbonate`, `SF6`, `KLOEEcal`, `driftGas`, `stGas_Ar` and `stGas_Ar19` (volume fractions were used as mass fractions), and the atomic mass of nitrogen, in `materialdefinition.py`.

## [v2026.11.20]

### Added
- Added the `prism` and `prism_nosand` options in MakeFile to build geometries with movable TMS and LAr detectors. Supports custom shifts using parameters `TMS_SHIFT` and `LAr_SHIFT`. For example, `make prism TMS_SHIFT="20000" LAr_SHIFT="15000"`.
- Added `prism_drift1` option which was missing from the addition above.
- Added an `anti_fiducial_nd_hall_with_larnoactive_no_tms_no_sand.gdml` geometry without NDLAr active volume, TMS and SAND.

### Changed
- Renamed all `anti_fiducial_*` geometries to to make obcious that ND-LAr has no active mass.

### Fixed
- Fixed the Y and Z widths of the vacuum gap between the GRAIN inner and outer vessel (`GRAIN_gap_between_vessels_lv`).

## [v2026.03.06]

### Changed
- Removed the stale SAND tracker geometry options from the default `sandopt` list. Only the supported full STT, full Drift-Chamber and Initial STT geometries are now built.
- Updated TMS cassette ordering to the final design (50 X, 32 Y; 8×(X+Y) + 22×(X+X+Y)) 
- Updated the active and passive layer thicknesses of ECAL modules to match the detector specifications, 620 um and 480 um respectively.
- Updated the shape of the SAND barrel module Al plate to a trapezoid matching the overall module shape.


## [v2025.08.11]

### Added

- Re-introduced the new cryostat window design
- Air to cryo window

### Changed

- Cryo window position by z=-0.5x4.765mm to remove overlap with WarmSteel
- Plywood membrane back to SSteel304
- ThermalInsulation material to Polyurethane

### Removed

- Remove SensDet from muon window
- PolyurethaneFoam from materials

## [v2025.08.08]

### Removed

- Removed new cryostat window and reverted to old design
  - New window needs further debugging

## [v2025.08.07]

### Added

- Automatic geometry render generation for automated tests

### Changed

- Changed to two different varaints of SAND for default geomeotries
  - STT1
  - DRIFT1

## [v2025.08.06]

### Fixed

- Bug where VaporBarrier was air instead of SSteel304.
- Bug where dz of Membrane was changed which had unexpected downstream effects.

## [v2025.08.05]

### Fixed

- Bug where warm steel material was set to air in previous release.

## [v2025.08.02]

### Added

- Added the option to build "old_window" in MakeFile to build the old design of the cryostat window

### Changed

- TMS new stacking plan for  PDR, 34 thin, 22 thick and 24 double thick steel planes
  - Introduce 3 diffrent TMS geometries, 3.2b, 4.2c and 4.2d in 1T magnetic field
- Changed the cryostat window design

### Removed

- Muon tagger as it's not in current engineering design

## [TDR_Production_geometry_v_1.2.0]

### Changed

- Change most rock to vaccuum. Only need rock in front, and a little around detectors
- TMS geometry update from CDR to PDR
  - Switch to 50 thin, 34 thick and 8 double thick steel planes with less material overburden in the y dimension
  - Change the dimension of scintillator bars, the amount of bars per module and the number of modules per layer
  - Introducing horizontal layer(X), currently in a vXuvXuv pattern with the first two layers being in front of the steel, while between the rest there is one layer of steel each in between
  - Increasing the air gap size
  - Double first layer of scintillator before the first layer of thin steel. There is also a layer of scintillator after the last layer of steel now

### Added

- Check for CHANGELOG update in PRs
- Versioning metadata to `volWorld`: `git_commit`, `git_branch`, `git_tag`, and `output_file_name`
- Add `draw_geometry.py` and `draw_all.sh`

## [TDR_Production_geometry_v_1.1.0]

### Changed

- Bump gegede to version 0.8.0
- Define default geometries in Makefile instead of bash script
- Implementation of the C-shaped volumes of the SAND ECAL Endcaps
- Change the NDLAr SensDet name from `TPCActive_shape` and `volTPCActive` to avoid inconsistency between prototype gdml and downstream configuration confusion
- Add ND-LAr only gdml configuration

### Removed

- Removed old gdml files from repo.
- Default geometry definitions that did not build (missing KLOE cfg file)

### Added
- Updated with standalone build of initial and complete STT configurations. `only_SAND_STT_Initial.gdml` `only_SAND_STT_Complete.gdml`
- generate complete ND geo with SAND provided with a Drift Chamber using target `sand_opt3_DRIFT1.gdml`

## [TDR_Production_geometry_v_1.0.3]

### Fixed

- Fixed use of TGeoManager::Import in scripts.

### Changed

- Changed drift length and ND gaps to reflect ND CAD gap lengths.
- `checkOverlaps.C` now takes an optional argument to choose the overlap checking method.
- CI now runs both types of overlap checks.

## [TDR_Production_geometry_v_1.0.2]

### Fixed

- Fixed Overlaps in TMS geometry.

### Changed
- `checkOverlaps.C` now uses sampling method.

## [TDR_Production_geometry_v_1.0.1]

### Changed

- Added production gdml with no LArActive to build script

## [TDR_Production_geometry_v_1.0]

### Changed

- Update `build_hall.sh` to build production geom with prod option

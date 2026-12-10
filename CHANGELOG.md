# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.0.5] - 2026-12-09

### Changed
- Depends on `autogeom==0.0.9` (was 0.0.7).

## [0.0.4] - 2026-12-09

### Changed
- **Breaking:** `Conformer` holds an `autogeom.Geometry` (`geometry`: symbols,
  coordinates, charge, and spin), which replaces `symbols` and `coordinates`.
- **Breaking:** `excited_levels` (energies above 0, sorted; empty by default) replaces
  `electronic_levels`. The ground level is at 0 with degeneracy `geometry.spin + 1`
  (2S + 1), or `ground_degeneracy` where that differs, e.g. 5 for O(³P₂).

### Added
- `Conformer.ground_level`, the ground `ElectronicLevel`.

## [0.0.3] - 2026-12-08
### Removed
- **Breaking:** `ktdata.types` moved to autogeom: import `FloatArray`, `IntArray`, `Shape`, `Len`, `Shaped`, `ShapeError`, and `Dim` from `autogeom.types`. ktdata now depends on (core) `autogeom==0.0.7`.

## [0.0.2] - 2026-12-04

### Added
- atom_count property to Conformer

## [0.0.1] - 2026-12-04

### Added
- Array fields check their shape: `Annotated[FloatArray, Shape(N, 3)]` converts to the
  annotation's dtype and serializes to nested lists. Named dimensions agree across the
  fields of a `Shaped` model, and `Len(N)` ties a sequence's length to them.
  A mismatch raises `ShapeError`, a `ValueError` (inside a `ValidationError` in a model).
- Field and model validations for Conformer, Species, PartitionFunctionInput,
  and PartitionFunctionOutput.

### Changed
- `FloatArrayField` is replaced by `Annotated[FloatArray, Shape(...)]`.
- Sequences in the models are lists, not tuples, and `temperatures` is an array.
- pydantic's lower bound is 2.11.

## [0.0.0] - 2026-12-02

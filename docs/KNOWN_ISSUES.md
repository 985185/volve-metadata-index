# Volve data quality observations

## ST10010 ZDC12 near and near-mid time stacks

**Observed in one local copy. Independent confirmation welcome.** The v1.0
catalog lists both names under `Seismic/ST0202vsST10010_4D/Stacks/`.

- `ST10010ZDC12-PZ-PSDM-KIRCH-NEAR-T.MIG_FIN.POST_STACK.3D.JS-017534.segy`
- `ST10010ZDC12-PZ-PSDM-KIRCH-NEAR-MID-T.MIG_FIN.POST_STACK.3D.JS-017534.segy`

The two inspected files matched byte for byte, including headers. Each was
791,121,200 bytes with SHA-256
`557d333508b9e2680010d76d0de9fbc7f81d561b8e9306e06d0bf1a3a6dbc8dc`.

To check the interpretation separately, inspect SEG-Y textual header lines
C04 and C24. In both copies C04 identifies a near stack and C24 records
the same 3–17.67 degree angle range. Both binary headers indicate 4 ms
sampling, 850 samples per trace and format code 1 (IBM floating point).

If your files match, count one near stack. Using the second as an independent
near-mid measurement would duplicate the near response in angle analysis
and could produce a misleading comparison with a baseline near-mid stack.
Keep both original paths for provenance.

### Reproduce locally

Run the [read-only verifier](../examples/verify_4d_stack.py) from the repository
root with Python 3.8+ and your own local copies. No additional packages required.

```sh
python3 examples/verify_4d_stack.py /path/to/Seismic/ST0202vsST10010_4D/Stacks
```

The script compares all bytes and reports both sizes and hashes. It does
not interpret headers. Exit status 0 confirms this exact pair, 1 indicates
different files or an unfamiliar digest, and 2 indicates an input problem
including two paths pointing to the same file.

Catalog paths alone cannot establish content identity or where duplication
occurred. This observation does not establish that every distribution has
the same bytes. If you can check a separate download, please report the
source version, sizes, hashes and angle descriptions without uploading data.

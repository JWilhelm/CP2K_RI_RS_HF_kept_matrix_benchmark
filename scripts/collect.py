"""Collect run time, memory, SCF steps, energy and the number of kept panels of all calculations.
Usage: python3 collect.py <results folder> > results.csv"""
import csv, glob, os, re, sys

def last(pattern, text):
    found = re.findall(pattern, text, re.M)
    return found[-1] if found else ""

rows = []
for folder in sorted(glob.glob(sys.argv[1] + "/*/*/")):
    version, test = folder.rstrip("/").split("/")[-2:]
    if version not in ("before", "after"):
        continue
    text = open(folder + "run.out", errors="replace").read() if os.path.exists(folder + "run.out") else ""
    read = lambda name: open(folder + name).read().strip() if os.path.exists(folder + name) else ""
    rows.append(dict(
        test=test, version=version, exit_code=read("exit_code"), memory_MB=read("memory_MB"),
        time_s=last(r"^ CP2K +\d+ +[\d.]+ +[\d.]+ +[\d.]+ +[\d.]+ +([\d.]+)", text),
        exchange_s=last(r"^ exchange_matrix_gamma +\d+ +[\d.]+ +[\d.]+ +[\d.]+ +[\d.]+ +([\d.]+)", text),
        scf_steps=last(r"SCF run converged in +(\d+)", text),
        dbcsr_products=last(r"^ dbcsr_multiply_generic +(\d+)", text),
        energy_Ha=last(r"ENERGY\| Total FORCE_EVAL.*?(-?\d+\.\d+)\s*$", text),
        kept_after_first_step=last(r"kept for the SCF +(\d+ of +\d+)", text),
        kept_GB=last(r"memory of the kept panels per MPI process \(GB\) +([\d.]+)", text),
        basis_functions=last(r"Number of orbital functions: +(\d+)", text)))
out = csv.DictWriter(sys.stdout, rows[0]); out.writeheader(); out.writerows(rows)

#!/usr/bin/env python3
"""Generează index.html cu o extragere Secret Santa criptată.
Fiecare nume primește mereu aceeași persoană; perechile nu apar în clar în sursă."""
import hashlib, json, secrets, random, unicodedata, pathlib

NAMES = ["Anuta", "Ion", "Andreea", "Liviu", "Denisa", "Adrian", "Marioara"]

def norm(s):
    s = unicodedata.normalize("NFD", s.strip().lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

def derangement(n):
    rng = random.SystemRandom()
    while True:
        p = list(range(n)); rng.shuffle(p)
        if all(p[i] != i for i in range(n)):
            return p

salt = secrets.token_hex(16)
perm = derangement(len(NAMES))
entries = {}
for i, giver in enumerate(NAMES):
    n = norm(giver)
    key_id = hashlib.sha256(f"id:{salt}:{n}".encode()).hexdigest()
    pad = hashlib.sha256(f"pad:{salt}:{n}".encode()).digest()
    target = NAMES[perm[i]].encode().ljust(32, b"\0")
    entries[key_id] = bytes(a ^ b for a, b in zip(target, pad)).hex()

tpl = pathlib.Path("template.html").read_text()
out = tpl.replace("__SALT__", salt).replace("__DATA__", json.dumps(entries)) \
         .replace("__NAMES__", json.dumps(NAMES))
pathlib.Path("index.html").write_text(out)
print("index.html generat (perechile nu sunt afișate)")

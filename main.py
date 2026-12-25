#!/usr/bin/env python3
"""Exact minimum set cover, least CPU.

Reads a batch of instances (T, then per instance "U M" and M subsets)
from /input/<id>.in and writes one answer per line to /output/<id>.out
(the make.fun grader layout).  With no /input file it falls back to
standard input -> standard output, as the brief describes.

Method per instance, all on Python-int bitmasks (U <= 40, M <= 64):
  * drop empty / duplicate / dominated subsets; -1 if some element is
    in no subset;
  * greedy cover for an upper bound;
  * lower bounds: ceil(U / largest subset) and a packing bound
    (elements no two of which share a subset each need their own set),
    the packing computed both in rarest-first order and dynamically
    (repeatedly take the element whose conflict set is smallest);
  * if the bounds meet, that is the answer; otherwise iterative
    deepening decision search from the lower bound up: can the
    uncovered elements be covered by d more subsets?  It branches on
    the rarest uncovered element, tries its covering subsets in
    decreasing gain order, drops dominated candidates and candidates
    whose gain is too small to reach the uncovered count in d sets
    (against the d largest subset sizes), prunes by the packing bound
    (inherited from the parent when that already fits) and memoises
    uncovered sets proved impossible for a given d.
"""

import os
import sys


def greedy_ub(masks, full):
    uncovered = full
    count = 0
    while uncovered:
        best_gain = 0
        best_mask = 0
        for m in masks:
            gain = (m & uncovered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best_mask = m
        uncovered &= ~best_mask
        count += 1
    return count


def solve_one(U, raw_masks):
    full = (1 << U) - 1
    union = 0
    seen = set()
    masks = []
    for m in raw_masks:
        m &= full
        union |= m
        if m and m not in seen:
            seen.add(m)
            masks.append(m)
    if union != full:
        return -1
    masks.sort(key=int.bit_count, reverse=True)
    kept = []
    for m in masks:
        for k in kept:
            if m & ~k == 0:
                break
        else:
            kept.append(m)
    masks = kept
    if len(masks) == 1:
        return 1

    coverers = [[] for _ in range(U)]
    conflict = [0] * U
    for i, m in enumerate(masks):
        mm = m
        while mm:
            low = mm & -mm
            e = low.bit_length() - 1
            coverers[e].append(i)
            conflict[e] |= m
            mm ^= low
    order = sorted(range(U), key=lambda e: len(coverers[e]))
    pack_items = [(1 << e, conflict[e]) for e in order]
    branch_items = [(1 << e, coverers[e]) for e in order]
    sizes = [m.bit_count() for m in masks]
    top_pref = [0]
    for s in sizes:
        top_pref.append(top_pref[-1] + s)

    def packing(uncovered, cap):
        blocked = 0
        count = 0
        for bit, conf in pack_items:
            if uncovered & bit and not blocked & bit:
                count += 1
                if count > cap:
                    return count
                blocked |= conf
        return count

    def packing_dynamic(uncovered):
        count = 0
        while uncovered:
            best_e = -1
            best_key = U + 1
            mm = uncovered
            while mm:
                low = mm & -mm
                e = low.bit_length() - 1
                key = (conflict[e] & uncovered).bit_count()
                if key < best_key:
                    best_key = key
                    best_e = e
                mm ^= low
            count += 1
            uncovered &= ~conflict[best_e]
        return count

    ub = greedy_ub(masks, full)
    lb = max(-(-U // sizes[0]), packing(full, U),
             packing_dynamic(full))
    if lb >= ub:
        return ub

    failed = {}  # uncovered -> largest d proved impossible

    def can(uncovered, d, parent_pack):
        if not uncovered:
            return True
        if d == 0:
            return False
        if failed.get(uncovered, -1) >= d:
            return False
        pop = uncovered.bit_count()
        if pop > top_pref[d]:
            failed[uncovered] = d
            return False
        # packing(uncovered) <= parent_pack, so only recompute it when
        # the inherited value could still exceed d.
        if parent_pack > d:
            pk = packing(uncovered, d)
            if pk > d:
                failed[uncovered] = d
                return False
        else:
            pk = parent_pack
        opts = None
        for bit, coverer_list in branch_items:
            if uncovered & bit:
                opts = coverer_list
                break
        need = pop - top_pref[d - 1]
        cands = []
        for i in opts:
            m = masks[i]
            gain = (m & uncovered).bit_count()
            if gain >= need:
                cands.append((gain, m))
        cands.sort(reverse=True)
        pruned = []
        for gain, m in cands:
            gm = m & uncovered
            for _, pm in pruned:
                if gm & ~pm == 0:
                    break
            else:
                pruned.append((gain, gm))
        for _, gm in pruned:
            if can(uncovered & ~gm, d - 1, pk):
                return True
        if failed.get(uncovered, -1) < d:
            failed[uncovered] = d
        return False

    for d in range(lb, ub):
        if can(full, d, U + 1):
            return d
    return ub


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    for _ in range(nums[0]):
        U, M = nums[pos], nums[pos + 1]
        pos += 2
        raw = []
        for _ in range(M):
            k = nums[pos]
            pos += 1
            mask = 0
            for _ in range(k):
                mask |= 1 << nums[pos]
                pos += 1
            raw.append(mask)
        out.append(str(solve_one(U, raw)))
    return "\n".join(out) + "\n"


def main():
    name = None
    if os.path.isdir("/input"):
        for entry in sorted(os.listdir("/input")):
            if entry.endswith(".in"):
                name = entry
                break
    if name is not None:
        with open(os.path.join("/input", name), "rb") as f:
            data = f.read()
        answer = solve_batch(data)
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "w") as f:
            f.write(answer)
    else:
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()

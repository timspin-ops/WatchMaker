# ETA 2824-2 / Sellita SW200-1 — Technical Audit Report

**Caliber ID:** `eta-2824-sw200`  
**Reference Files:**
- Data: [`eta-2824-sw200.json`](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/eta-2824-sw200.json)
- Audit: [`eta-2824-sw200_AUDIT.md`](file:///c:/Users/timsp/OneDrive/Desktop/WatchMaker/PalletAndPinion/Resources/Calibers/eta-2824-sw200_AUDIT.md)

**Legal / IP Note:** Written entirely in original wording using only factual public horological specifications. No copyrighted manufacturer PDFs, diagrams, logos, or text were copied.

---

## 1. Summary Metrics (Validated via Python)

| Metric | Value |
|---|---|
| **Distinct Part Entries** | **91** |
| **Total Individual Piece Quantity Sum** | **121** *(includes optional SW200-1 26th jewel variant)* |
| **Screw Entries / Total Screws** | **13 entries / 21 screws** *(vs. `screwCountApprox: 20`)* |
| **Service Steps (Sequential `order` 1..N)** | **18 steps** *(zero `stepNumber` legacy field)* |
| **Troubleshooting Entries** | **7** |
| **UTF-8 BOM Check** | **Pass (zero BOM)** |
| **Forbidden Term Check ("Magic Lever")** | **Pass (0 occurrences)** |
| **Swift Codable Schema & Enum Validation** | **Pass (all checks)** |

### Piece Quantity Breakdown by Sub-Assembly
| Sub-Assembly | Piece Total |
|---|---|
| `rotor` | 19 |
| `balance` | 18 |
| `pallet` | 9 |
| `geartrain` | 32 |
| `keylessCalendar` | 27 |
| `mainplate` | 16 |
| **Total** | **121** |

---

## 2. Exact Jewel Map Audit (25J ETA 2824-2 vs. 26J Sellita SW200-1)

| Location | Count | Reference |
|---|---|---|
| Balance assembly (2 hole + 2 cap + 1 roller/impulse) | **5** | Incabloc upper/lower + roller table |
| Pallet fork / escapement (2 pallet stones + 2 pivot jewels) | **4** | Entry/exit ruby stones + upper/lower pivot hole jewels |
| Going train (Center/3rd/4th/Escape × 2) | **8** | Pressed-in ruby hole jewels |
| **Base Movement Subtotal** | **17** | — |
| Automatic winding module (reversers/reduction/framework bearings) | **8** | Exact per-wheel internal split unverified publicly |
| **ETA 2824-2 Total** | **25** | Exact match |
| Sellita SW200-1 extra jewel (upper barrel arbor beneath ratchet wheel) | **+1** | Optional variant part included in JSON |
| **Sellita SW200-1 Total** | **26** | Exact match |

---

## 3. Independent Sub-Agent Verification & Corrections Integrated

Two independent `horology_researcher` sub-agents were invoked and their findings cross-checked against each other and the legacy `calibers.json` entry:

1. **BOM & Jewel Auditor (`205ed188-c595-4acc-8758-2d7504005bce`)**
2. **Service Order Auditor (`ae034069-8832-487e-9667-7e9524a724e0`)**

### Critical Errors Caught & Fixed from Legacy Entry
| Area | Legacy Entry Error | Verified Real-World Correction |
|---|---|---|
| **Stem Release Mechanism** | Listed a "Setting Lever Screw" (`"loosen 1–1.5 turns"`) with fabricated dimensions | **Push-button / push-pin detent** on setting lever (`#443`), NOT a screw. Must be depressed **only** with crown pulled to **Time-Setting position (Position 2)**. |
| **Crown Wheel Screw Thread** | Unconfirmed / generic warning | Confirmed **LEFT-HAND (reverse) thread** — turn **clockwise to loosen**, counter-clockwise to tighten. |
| **Ratchet Wheel Screw Thread** | Unconfirmed | Confirmed **RIGHT-HAND (standard) thread** (`#5415`). |
| **Hacking / Stop-Seconds Lever** | Completely missing from BOM & steps | Added **Balance Stop Lever (`#9433`)**. Tail rides inside **sliding pinion (`#407`)** groove on the dial side; sliding pinion must be removed before lifting `#9433`. |
| **Dial Foot Locking Mechanism** | Ambiguous tab wording | Confirmed **lateral (side-edge) dial foot screws** (not top-facing eccentric tabs). |
| **Pallet Bridge Screw Count** | `qty: 1` | Corrected to **`qty: 2`** (`ETA #5125`, shares `#5105` bridge screw family). |
| **Train Bridge Screw Count** | `qty: 3` | Corrected to **`qty: 2`** (`ETA #5110`, shares `#5105` bridge screw family). |
| **Barrel Bridge Screw Count** | `qty: 3` | Confirmed **`qty: 3`** (`ETA #5105`). |
| **Automatic Module Removal** | Generic order | Corrected to remove rotor first, then lift the **entire modular automatic unit** via its **2 retaining screws** (`#51134`/`#51143` family). |
| **Reversing Wheel Lubrication** | Generic/dry note | Corrected to **Lubeta V105/V106 immersion** (no heavy grease or excess oil — prevents "helicopter rotor"). |
| **Teardown Step Order** | Legacy 12 steps had keyless before hands, date after barrel, C-clips & shock jewels tacked on last | Replaced with exact 18-step real-world teardown sequence: Caseback → Stem release (Pos 2) → Uncase → Hands → Dial → Rotor → Auto module → Mainspring let-down → Date calendar → Motion works → Keyless + hacking lever → Balance → Pallet → Train → Ratchet/Crown(LH)/Click → Barrel/Mainspring → Both Incabloc shock settings → Bare mainplate inspection. |
| **Unverified Dimensions** | Legacy file contained hardcoded screw lengths/head diameters (e.g. `M0.90 × 2.30 mm`) | Cleared all unverified factory-only dimensions to `null`. Retained only genuinely public dimensions (`25.60 mm` Ø, `Tap 10 (0.90 mm)`, and aftermarket mainspring range noted explicitly as a range). |

---

## 4. Honestly Unverified / Factory-Only Data (Set to `null`)

The following proprietary factory specifications could not be unanimously verified from public horological sources and were intentionally left `null` rather than guessed:
- Exact thread pitches, lengths, and head diameters for individual screws (`#5105`, `#5110`, `#5121`, `#5125`, `#52595`, `#5415`, crown wheel screw, auto retaining screws, click screw, lateral dial foot screws, casing screws).
- Exact per-wheel internal jewel assignment across the **8 jewels** inside the automatic winding module.
- Exact factory-nominal barrel turn count to full wind and factory blueprint mainspring dimensions (only aftermarket ranges `~1.23–1.25 × 0.125–0.134 × 400–420 mm` are publicly cited).
- Exact ruby jewel hole bore / outer diameters.
- Revision-specific outer date-ring cover plate screw count variations beyond base ETA `#2595` / `#52595`.
- Case-specific external part dimensions (dial, hands, crystal, caseback, gasket, spacer ring, crown).

---

## 5. Complete Screw Inventory (13 Entries / 21 Total Screws)
| Part ID | Screw Name | Qty | Ref Code |
|---|---|---|---|
| `eta-2824-sw200-rotor-screw` | Rotor Bearing Retaining Screw | 1 | Screw — Rotor |
| `eta-2824-sw200-auto-framework-screw` | Automatic Module Retaining Screw | 2 | ETA #51134 / #51143 family |
| `eta-2824-sw200-balance-cock-screw` | Balance Cock Screw | 1 | ETA #5121 |
| `eta-2824-sw200-pallet-bridge-screw` | Pallet Bridge Screw | 2 | ETA #5125 |
| `eta-2824-sw200-barrel-bridge-screw` | Barrel Bridge Screw | 3 | ETA #5105 |
| `eta-2824-sw200-ratchet-screw` | Ratchet Wheel Screw (Right-Hand Thread) | 1 | ETA #5415 |
| `eta-2824-sw200-crown-screw` | Crown Wheel Screw (LEFT-HAND Reverse Thread!) | 1 | Screw — Crown Wheel (LH) |
| `eta-2824-sw200-click-screw` | Barrel Click Screw | 1 | Screw — Click |
| `eta-2824-sw200-train-bridge-screw` | Gear Train Bridge Screw | 2 | ETA #5110 |
| `eta-2824-sw200-setting-lever-jumper-screw` | Setting Lever Jumper / Cover Plate Screw | 2 | Screw — Setting Lever Jumper |
| `eta-2824-sw200-date-maintaining-screw` | Date Maintaining Plate Screw | 1 | ETA #52595 |
| `eta-2824-sw200-dial-foot-screw` | Lateral (Side-Edge) Dial Foot Securing Screw | 2 | Screw — Dial Foot (Lateral) |
| `eta-2824-sw200-casing-screw` | Movement Casing Clamp Screw | 2 | Screw — Casing |
| **Total** | | **21** | |

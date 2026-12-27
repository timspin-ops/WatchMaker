# Pallet & Pinion — App Store Connect Launch Kit

## App Identity
- **App Name:** Pallet & Pinion
- **Bundle ID:** `com.palletandpinion.app`
- **Category:** Utilities / Reference
- **Price:** Free (no ads, no subscriptions, no tracking, no account)
- **Subtitle (≤30 chars):** `Watch Repair & 3D Calibers` *(26 chars)*

## Promotional Text (≤170 chars)
Explore 10 mechanical watch calibers in interactive 3D, follow original teardown & reverse rebuild guides, pin macro photos, and recover fast with Rescue Mode—100% offline.

## Keywords (≤100 chars)
`watch repair,horology,caliber,NH35,ETA 2824,6497,Miyota,7750,teardown,rebuild,watchmaker,3D`

## Description
**Pallet & Pinion** is a serene, offline-first mechanical watch repair companion crafted for hobbyists, beginners, and bench watchmakers.

• **Interactive 3D Explodable Movements:** Orbit 360°, pinch-to-explode stacked sub-assemblies, and tap any layer to inspect its cleaning rule, lubrication spec, and watchmaker tips.
• **10 Factual Caliber Guides:** Deep coverage for ETA / Unitas 6497-1, TMI NH35A, NH36A, NH34A GMT, Miyota 8215, Miyota 9015, ETA 2824-2 / Sellita SW200-1, Seiko 7S26, Seiko 4R36, and Valjoux / ETA 7750.
• **Guided Teardown & Reverse Rebuild:** Step-by-step instructions, fragile-part cautions, exact screwdriver/tweezer suggestions, lubrication cues, and end-shake motion checks.
• **Macro Photo Pins & Ghost Overlay:** Capture on-device photos before lifting bridges, drop numbered screw pins, assign Tray A1–C4 pockets and cleaning baskets, and align parts with semi-transparent Ghost Overlay during rebuild.
• **Emergency HELP Rescue Mode:** Already took a watch apart? Check off what’s loose on your bench to get immediate safety triage and a tailored recovery plan with troubleshooting hints.
• **100% Private & Free:** No accounts, no subscriptions, no ads, no analytics, and zero network requests.

*Independent Reference Notice: Pallet & Pinion uses only publicly known factual horological specifications and original artwork/text. It is not affiliated with or endorsed by Seiko, TMI, Citizen/Miyota, ETA, or Sellita.*

## GitHub Actions TestFlight Secrets
Configure these repository secrets in GitHub → Settings → Secrets and variables → Actions:
- `APPLE_TEAM_ID`
- `ASC_KEY_ID`
- `ASC_ISSUER_ID`
- `ASC_KEY_P8_BASE64`

## Privacy Policy (App Store Connect Ready)
**Effective Date:** December 27, 2026

Pallet & Pinion collects **zero** personal data, analytics, crash telemetry, or advertising identifiers.
- No account registration or backend servers are used.
- Macro photos, numbered screw pins, tray assignments, and step progress are stored **exclusively on your device** inside the app's sandboxed storage (`UserDefaults` and `Documents/MacroPhotos`).
- Deleting the app permanently removes all locally stored bench data.

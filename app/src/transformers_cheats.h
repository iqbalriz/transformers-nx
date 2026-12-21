// transformers-nx: runtime cheats ported from the Xbox 360 XYZEngine trainer
// "Trainer(RETROBYTE).xex".  The original code patched powerpc instructions for TU0; the
// TU1 equivalents are applied in the recompiled game code (tools/transformers_cheats.py),
// and the switches live here so the in-game menu and the hooks see the same state.
#pragma once

#include <cstdint>

namespace transformers::cheats {

enum Cheat : int {
  kDemiGod = 1,
  kInstantKill = 2,
  kInfiniteAmmo = 3,
  kInfiniteNitro = 4,
};

// Read by the recompiled code.  Values live in CVars so the game menu can apply a toggle at once
// and the player can also set them in transformers.toml.
bool Active(Cheat cheat);

// The pure arithmetic the generated TU1 code calls at the instruction-hook sites.
// damage_bits is the float bits read from the damage argument. target_flag must be read from
// [target+1580] bit 17 at the hook: r10 held that bit in the TU0 trainer stub, but the TU1
// recompilation makes guest calls between computing it and the hook, and those overwrite r10.
// requested_ammo is the r4 argument (1 for a single shot). The 900000.0f encoding is the one
// the TU0 stub loaded from 0x910234E4.
inline constexpr std::uint32_t kTrainerDamageBits = 0x495BBA00u;  // 900000.0f
// The normal nitro increment table holds 0.0.  The TU0 trainer reused the caller's f17 as the
// replacement addend, but TU1 does not initialize f17 here; add a finite full-scale gain instead.
// The game clamps nitro at 10.0 (0x41200000) and treats a value at or above it as full.
inline constexpr float kInfiniteNitroGain = 10.0f;
std::uint32_t AdjustDamageBits(std::uint32_t damage_bits, std::uint32_t target_flag);
std::uint32_t AdjustAmmoAfterShot(std::uint32_t remaining, std::uint32_t requested_ammo);

}  // namespace transformers::cheats

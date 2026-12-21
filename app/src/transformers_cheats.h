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

// The pure arithmetic the generated TU1 code calls at the two instruction-hook sites.
// damage_bits and target_flag are the values in the original PowerPC registers: target_flag is
// derived from [player+1580] bit 17; requested_ammo is the r4 argument (1 for a single shot).
// The 900000.0f encoding is the one the TU0 stub loaded from 0x910234E4.
inline constexpr std::uint32_t kTrainerDamageBits = 0x495BBA00u;  // 900000.0f
std::uint32_t AdjustDamageBits(std::uint32_t damage_bits, std::uint32_t target_flag);
std::uint32_t AdjustAmmoAfterShot(std::uint32_t remaining, std::uint32_t requested_ammo);

}  // namespace transformers::cheats

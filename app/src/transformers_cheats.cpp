#include "transformers_cheats.h"

#include <rex/cvar.h>

// Names and defaults follow the four toggles in the source trainer.  "false" is its default.
REXCVAR_DEFINE_BOOL(transformers_cheat_demi_god, false, "Transformers/Cheats",
                    "Demi God Mode (Xbox 360 trainer): incoming damage to the player is zero");
REXCVAR_DEFINE_BOOL(transformers_cheat_instant_kill, false, "Transformers/Cheats",
                    "Instant Kill (Xbox 360 trainer): damage dealt to non-player targets is 900000");
REXCVAR_DEFINE_BOOL(transformers_cheat_infinite_ammo, false, "Transformers/Cheats",
                    "No Reload + Inf Ammo (Xbox 360 trainer): a one-round shot restores the ammo count to 5");
REXCVAR_DEFINE_BOOL(transformers_cheat_infinite_nitro, false, "Transformers/Cheats",
                    "Inf Nitro (Xbox 360 trainer): boosts the nitro gain with the trainer's f17 term");

namespace transformers::cheats {

bool Active(Cheat cheat) {
  switch (cheat) {
    case kDemiGod:
      return REXCVAR_GET(transformers_cheat_demi_god);
    case kInstantKill:
      return REXCVAR_GET(transformers_cheat_instant_kill);
    case kInfiniteAmmo:
      return REXCVAR_GET(transformers_cheat_infinite_ammo);
    case kInfiniteNitro:
      return REXCVAR_GET(transformers_cheat_infinite_nitro);
    default:
      return false;
  }
}

std::uint32_t AdjustDamageBits(std::uint32_t damage_bits, std::uint32_t target_flag) {
  // The X360 stub tested r10: target_flag == 1 is the player and every other target takes the
  // Instant Kill value.  Keeping this in one place also makes the two damage toggles mutually
  // exclusive for a single hit, as in Trainer(RETROBYTE).xex.
  if (target_flag == 1 && Active(kDemiGod))
    return 0;  // 0.0f
  if (target_flag != 1 && Active(kInstantKill))
    return kTrainerDamageBits;
  return damage_bits;
}

std::uint32_t AdjustAmmoAfterShot(std::uint32_t remaining, std::uint32_t requested_ammo) {
  // TU0's stub replaced the subf result with 5 for a one-round shot.  Its r22 callback-pointer
  // sentinel was register allocation specific to TU0; TU1's equivalent guard is the shot size.
  if (requested_ammo == 1 && Active(kInfiniteAmmo))
    return 5;
  return remaining;
}

}  // namespace transformers::cheats

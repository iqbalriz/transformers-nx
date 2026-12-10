// transformers-nx (2026-12-10, the user: the open world is heavy; blacklight_reswitch cuts Prototype's crowd): the
// pedestrian limit's probe (transformers_crowd_probe_s, off: it only reads) and the crowd density setting
// (transformers_crowd_density, 100 = the game's own; the game menu's row).
//
// What the code says (docs/transformers-notes.md, "Pedestrian caps"): sub_8217E290(manager, kind) finds a free
// pedestrian slot (480 bytes each, 310 slots) or returns -1. It refuses when the manager's alive count (u16 at
// manager+42388) has reached F x 310, F the float at 0x827AD3F0 (zero-initialised data, set at run time); kind 0
// searches slots 0..max-1, max the level's SETLEVELMAXPATHPEDS (u32 at *(0x82754028)+2816, 260 unless a level's
// script sets it), kind 1 the 50 slots 260-309. The probe logs those inputs and the answers every few seconds.

#include <rex/cvar.h>
#include <rex/hook.h>
#include <rex/logging.h>
#include <rex/ppc.h>

#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstring>

REXCVAR_DEFINE_DOUBLE(transformers_crowd_probe_s, 0.0, "Transformers/Debug",
                      "Every this many seconds, log the pedestrian slot search's inputs (alive count, factor at "
                      "0x827AD3F0, the level's max path pedestrians) and its answers; 0 = off")
    .lifecycle(rex::cvar::Lifecycle::kInitOnly);
// The density setting, as blacklight_reswitch's prototype_crowd_density: below 100, a new ambient pedestrian (the slot
// search's kind 0) is refused once the alive count reaches this percent of the game's own limit (the smaller of
// F x 310 and the level's max path pedestrians). Kind 1 (the 50 slots 260-309) is never refused here. Pedestrians
// already alive stay; the street thins as they leave. The game menu's "Crowd density" row (100, 75, 50, 25) sets it
// while playing (read at every search). Console run 20 (docs/transformers-notes.md): 40 % gave 40-58 % fewer
// pedestrians and about 4.5 % more frames in the open world.
REXCVAR_DEFINE_INT32(transformers_crowd_density, 100, "Transformers/Graphics",
                     "Ambient pedestrians in percent of the game's own limit (100: as on the Xbox 360; the game menu's "
                     "Crowd density row changes it at once)")
    .range(10, 100);

namespace transformers_crowd {
namespace {
uint32_t U32(const uint8_t* base, uint32_t a) {
  uint32_t v;
  std::memcpy(&v, base + a, 4);
  return __builtin_bswap32(v);
}
uint16_t U16(const uint8_t* base, uint32_t a) {
  uint16_t v;
  std::memcpy(&v, base + a, 2);
  return __builtin_bswap16(v);
}
float F32(const uint8_t* base, uint32_t a) {
  const uint32_t u = U32(base, a);
  float f;
  std::memcpy(&f, &u, 4);
  return f;
}
constexpr uint32_t kFactor = 0x827AD3F0u, kLevelPointer = 0x82754028u, kMaxPathPeds = 2816, kAlive = 42388;
std::atomic<int64_t> g_next_ns{0};
std::atomic<uint32_t> g_calls[2], g_refused[2], g_cut;
}  // namespace
}  // namespace transformers_crowd

REX_EXTERN(__imp__sub_8217E290);
REX_HOOK_RAW(sub_8217E290) {
  namespace c = transformers_crowd;
  const double every = REXCVAR_GET(transformers_crowd_probe_s);
  const int density = REXCVAR_GET(transformers_crowd_density);
  if (every <= 0.0 && density >= 100) {
    __imp__sub_8217E290(ctx, base);
    return;
  }
  const uint32_t manager = ctx.r3.u32;
  const int kind = (ctx.r4.u32 & 0xFF) ? 1 : 0;
  const uint16_t alive = c::U16(base, manager + c::kAlive);
  int32_t slot;
  bool cut = false;
  if (kind == 0 && density < 100) {
    const float game_limit = c::F32(base, c::kFactor) * 310.0f;
    const uint32_t level = c::U32(base, c::kLevelPointer);
    const float max_path = level ? float(c::U32(base, level + c::kMaxPathPeds)) : 260.0f;
    const float limit = (game_limit < max_path ? game_limit : max_path) * float(density) / 100.0f;
    cut = float(alive) >= limit;
  }
  if (cut) {
    ctx.r3.u64 = uint64_t(int64_t(-1));  // as the game's own "no free slot"
    slot = -1;
    c::g_cut.fetch_add(1, std::memory_order_relaxed);
  } else {
    __imp__sub_8217E290(ctx, base);
    slot = int32_t(ctx.r3.u32);
  }
  if (every <= 0.0) return;
  c::g_calls[kind].fetch_add(1, std::memory_order_relaxed);
  if (slot < 0) c::g_refused[kind].fetch_add(1, std::memory_order_relaxed);
  const int64_t now = std::chrono::duration_cast<std::chrono::nanoseconds>(
                          std::chrono::steady_clock::now().time_since_epoch()).count();
  int64_t next = c::g_next_ns.load(std::memory_order_relaxed);
  if (now < next || !c::g_next_ns.compare_exchange_strong(next, now + int64_t(every * 1e9))) return;
  const float factor = c::F32(base, c::kFactor);
  const uint32_t level = c::U32(base, c::kLevelPointer);
  const uint32_t max_path = level ? c::U32(base, level + c::kMaxPathPeds) : 0;
  REXLOG_INFO(
      "[transformers_crowd] manager {:08X}: alive {}, factor {:.4f} (limit {:.1f}), level max path peds {}; "
      "searches since the last line: path {} ({} refused, {} of them by transformers_crowd_density {} %), kind 1 {} "
      "({} refused); this one kind {} -> slot {}",
      manager, alive, factor, factor * 310.0f, max_path, c::g_calls[0].exchange(0), c::g_refused[0].exchange(0),
      c::g_cut.exchange(0), density, c::g_calls[1].exchange(0), c::g_refused[1].exchange(0), kind, slot);
}

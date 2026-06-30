// Graphics/TTS/trace no-op bindings for the headless planet extractor.
// The FORTH runs its real asm/graphics into emulated VGA RAM; we never
// display anything, so every Graphics* call is a no-op and key input comes
// from the FillKeyboardBufferString input buffer (handled inside call.cpp).
#include <cstdint>
#include <string>
#include <unordered_map>
#include <optional>

#include "graphics.h"      // real types (Rotoscope, MissileRecord, OrbitState, PlanetSurface, ...)
#include "vstrace.h"
#include "../tts/speech.h"

// ---- headless keyboard queue (the FORTH reads input via these) --------
#include <deque>
static std::deque<uint16_t> g_keys;

void GraphicsPushKey(uint16_t k) { g_keys.push_back(k); }
void g_keys_clear() { g_keys.clear(); }
bool GraphicsHasKey() { return !g_keys.empty(); }
uint16_t GraphicsGetKey() {
    if (g_keys.empty()) return 0xFFFF;   // sentinel: KEY case rewinds + returns CHARINPUT
    uint16_t k = g_keys.front(); g_keys.pop_front(); return k;
}
uint16_t GraphicsGetChar() { return GraphicsGetKey(); }

// ---- captured text output (the analysis screen renders via these) -----
#include <string>
std::string g_textbuf;
void GraphicsText(char* s, int n) { g_textbuf.append(s, n); }
void GraphicsChar(unsigned char c) { g_textbuf.push_back((char)c); }
void GraphicsCarriageReturn() { g_textbuf.push_back('\n'); }
void GraphicsSetCursor(int, int) { g_textbuf.push_back(' '); }

// ---- graphics no-ops --------------------------------------------------
void GraphicsUpdate() {}
void GraphicsMode(int) {}
void GraphicsClear(int, uint32_t, int) {}
void GraphicsLine(int, int, int, int, int, int, uint32_t) {}
void GraphicsPixel(int, int, int, uint32_t, Rotoscope) {}
void GraphicsPixelDirect(int, int, uint32_t, uint32_t, Rotoscope) {}
void GraphicsBLT(int16_t, int16_t, int16_t, int16_t, const char*, int, int, uint32_t, Rotoscope) {}
void GraphicsSetDeadReckoning(int16_t, int16_t,
    const std::vector<Icon>&, const std::vector<Icon>&, uint16_t,
    const StarMapSetup&, const std::vector<MissileRecordUnique>&,
    std::vector<LaserRecord>&, std::vector<Explosion>&) {}
void GraphicsDeleteMissile(uint64_t, const MissileRecord&) {}
void GraphicsMoveSpaceMan(uint16_t, uint16_t) {}
void GraphicsReportGameFrame() {}
void GraphicsSetOrbitState(OrbitState, std::optional<vec3<float>>) {}
void GraphicsSplash(uint16_t, uint16_t) {}
void GraphicsInitPlanets(std::unordered_map<uint32_t, PlanetSurface>) {}
void GraphicsCopyLine(uint16_t, uint16_t, uint16_t, uint16_t, uint16_t) {}
uint8_t GraphicsPeek(int, int, uint32_t, Rotoscope*) { return 0; }
uint32_t GraphicsPeekDirect(int, int, uint32_t, Rotoscope*) { return 0; }
int16_t GraphicsFONT(uint16_t, uint32_t, int, int, int, int, uint32_t) { return 0; }
void GraphicsSaveScreen() {}

// ---- trace no-ops -----------------------------------------------------
UserMarks& UserMarks::getInstance() { static UserMarks u; return u; }
void UserMarks::initialize(const std::string&) {}
void UserMarks::emit(const std::string&) {}
void UserMarks::startTraceSystem() {}
void UserMarks::stopTraceSystem() {}
UserMarks::UserMarkRange::UserMarkRange(const std::string&) {}
UserMarks::UserMarkRange::~UserMarkRange() {}

// ---- tts no-ops -------------------------------------------------------
void InitTextToSpeech() {}
void SayText(std::string, int) {}
void StopSpeech() {}

// ---- sound no-ops -----------------------------------------------------
void BeepOn() {}
void BeepTone(uint16_t) {}
void BeepOff() {}

// ---- graphics/runtime globals call.cpp references ---------------------
#include <atomic>
#include <vector>
FrameSync frameSync;
uint32_t colortable[16] = {
    0x000000,0x0000AA,0x00AA00,0x00AAAA,0xAA0000,0xAA00AA,0xAA5500,0xAAAAAA,
    0x555555,0x5555FF,0x55FF55,0x55FFFF,0xFF5555,0xFF55FF,0xFFFF55,0xFFFFFF };
bool graphicsIsShutdown = false;
std::atomic<bool> stopEmulationThread{false};
std::vector<uint8_t> serializedRotoscope;
std::vector<uint8_t> serializedSnapshot;

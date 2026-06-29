// Lean headless planet extractor: boots the real Starflight FORTH in the
// 8086 emulator (graphics stubbed), runs the game's own SET-PLANET +
// analysis words per planet, and dumps the computed attributes.
//
// Boot: InitCPU -> InitEmulator("") (loads STAR0/A/B) -> EnableInterpreter
//       (patch.c) -> drive Step() until it blocks for input, then feed
//       FORTH command lines via FillKeyboardBufferString.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <cstdarg>

#include "../../src/cpu/cpu.h"
#include "../../src/emul/call.h"
#include "../../src/patch/patch.h"

// --- live, flushed heartbeat so progress is visible WITHOUT blocking the
//     shell: tail tools/planet_extract/_progress.txt in another window.
static FILE* g_hb = nullptr;
static time_t g_start = 0;
static void HB(const char* fmt, ...)
{
    if (!g_hb) { g_hb = fopen("tools/planet_extract/_progress.txt", "w"); g_start = time(nullptr); }
    if (!g_hb) return;
    va_list a; va_start(a, fmt);
    fprintf(g_hb, "[%4llds] ", (long long)(time(nullptr) - g_start));
    vfprintf(g_hb, fmt, a);
    va_end(a);
    fputc('\n', g_hb);
    fflush(g_hb);   // <-- key: visible immediately
}

extern void GraphicsPushKey(uint16_t);  // gfxstub: enqueue a key

// Drive the FORTH until KEY-on-empty returns CHARINPUT (input drained), it
// dies, or it hits the wall-clock cap (so it can NEVER silently hang).
static void Continue()
{
    for (long long n = 0; ; n++)
    {
        enum RETURNCODE ret = Step();
        if (ret == ERROR) { HB("emu ERROR at step %lld", n); exit(1); }
        if (ret != OK && ret != EXIT) return;   // CHARINPUT/STOP: wants input
        if (n && (n % 2'000'000 == 0)) HB("  ...%lldM steps", n / 1'000'000);
        if ((n & 0x3FFFF) == 0 && time(nullptr) - g_start > 5) {
            HB("WALL-CLOCK 5s -- aborting (stuck at last marker above)"); exit(2);
        }
    }
}

// Feed a line of FORTH source through the keyboard queue (CR-terminated).
static void Feed(const char* cmd)
{
    for (const char* p = cmd; *p; p++)
        GraphicsPushKey((unsigned char)(*p == '\n' ? '\r' : *p));
    Continue();
}

// Set up one planet's context and read back surftype/atmo via the game's
// own PLSET-OV words (mirrors src/extract/extractplanetsdata.c).
static void SetupPlanet(int seed, unsigned sysoff, unsigned instoff, int orbit)
{
    char b[256];
    sprintf(b, "%i GLOBALSEED !\n", seed);                       Feed(b); HB("  GLOBALSEED set");
    sprintf(b, "%u %u (SYSTEM) 1.5!\n", sysoff & 0xFFFF, sysoff >> 16); Feed(b); HB("  (SYSTEM) set");
    sprintf(b, "%u %u (PLANET) 1.5!\n", instoff & 0xFFFF, instoff >> 16); Feed(b); HB("  (PLANET) set");
    // (ORBIT) fiddling from the old source used a stale hardcoded instance
    // addr; (PLANET) already pins the exact planet, so try SET-PLANET alone.
    Feed("SET-PLANET\n");                                       HB("  SET-PLANET ran");
}

static void ReadAtmosphere(int idx)
{
    // pushes: SURFTYPE, ATMO, ATMO.DENSITY, ATMO.ACTIVITY
    Feed("PLSET-OV SURFTYPE C@ ATMO @ ATMO.DENSITY C@ ATMO.ACTIVITY @\n");
    HB("planet %d  surftype=%d atmo=%d density=%d activity=%d", idx,
       Read16(regsp + 8), Read16(regsp + 6), Read16(regsp + 4), Read16(regsp + 2));
    Pop(); Pop(); Pop(); Pop();
}

int main(int argc, char** argv)
{
    InitCPU();
    InitEmulator("");          // empty path -> load raw STAR0/STARA/STARB
    setvbuf(stdout, NULL, _IONBF, 0);   // unbuffered: last printed word = culprit
    HB("start: InitCPU/InitEmulator ok");
    EnableInterpreter();       // patch.c: BOOT-HOOK + decrypt dictionary
    DisableInterpreterOutput();// silence "ok"/CR echo
    HB("EnableInterpreter ok; cold-starting...");
    Continue();                // run cold start until it waits for input
    HB("cold start drained");

    Feed("CCLR\n");                            HB("after CCLR");
    Feed("STARTER\n");                         HB("after STARTER");
    Feed("MOUNTA\nLDFONTS\n");                 HB("after MOUNTA/LDFONTS");
    Feed("GAME-OV\nMOUNTB\n?EGA ON\nGDE\n");   HB("after GAME-OV/MOUNTB/EGA/GDE -- BOOT OK");

    // smoke test: Heaven = 145,107 orbit 4, inst 0x1655, sys 0x1621, seed 0x0057
    SetupPlanet(0x0057, 0x1621, 0x1655, 4);    HB("after SET-PLANET");
    ReadAtmosphere(0);
    HB("DONE");
    return 0;
}

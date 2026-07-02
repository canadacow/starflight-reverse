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
#include <string>

#include "../../src/cpu/cpu.h"
#include "../../src/emul/call.h"
#include "../../src/patch/patch.h"
#include "starsystem.h"     // planets[] catalog (seed/system/orbit per planet)
#include "../../src/emul/instance.h"  // instances{} map + SF_INSTANCE_NEBULA
#include "../../src/emul/fract.h"     // FractalGenerator (full-res surfaces)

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
extern void g_keys_clear();             // gfxstub: drop unconsumed keys
static bool g_err = false;              // set when a step errors / runs too long
static void Boot();                     // fwd (used by DumpNebulae on recovery)

// call.cpp internals reused to walk instances exactly like the map-draw code:
// SET-CURRENT the instance, then read its opened record at 0x63ef+field.
void ForthPushCurrent(uint32_t iaddr);  // >C + SET-CURRENT (opens record)
void ForthPopCurrent();                 // CDROP

// Drive the FORTH until KEY-on-empty returns CHARINPUT (input drained), it
// dies, or a SINGLE command exceeds the per-call watchdog (so it can never
// silently hang, even across the long 811-planet run).
static void Continue()
{
    clock_t t0 = clock();
    for (long long n = 0; ; n++)
    {
        enum RETURNCODE ret = Step();
        if (ret == ERROR) { g_err = true; return; }   // skip+reboot in main loop
        if (ret != OK && ret != EXIT) return;          // CHARINPUT/STOP: wants input
        if ((n & 0x3FFFF) == 0 &&
            (double)(clock() - t0) / CLOCKS_PER_SEC > 4.0) {
            g_err = true; return;                      // command ran too long
        }
    }
}

// Feed a line of FORTH source through the keyboard queue (CR-terminated).
static void Feed(const char* cmd)
{
    if (g_err) return;                                 // a prior step errored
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
    // (ORBIT) must be a valid NON-ZERO instance for SET-PLANET (it hangs on the
    // Arth home system when (ORBIT)=0). The previous planet's ReadPlanet zeroes
    // it, so reset it here to the planet instance before SET-PLANET. ReadPlanet
    // zeroes it again only for PLAN-RUL's deterministic GLOBALSEED path.
    sprintf(b, "%u %u (ORBIT) 1.5!\n", instoff & 0xFFFF, instoff >> 16); Feed(b);
    Feed("SET-PLANET\n");                                       HB("  SET-PLANET ran");
}

// Push N planet attributes via PLSET-OV; stack top is at regsp+2, so the
// i-th pushed value (0-based) is at regsp + 2*(N-i).
static FILE* g_csv = nullptr;
static void ReadPlanet(const PLANETENTRY& p)
{
    // Push the address of the current-planet record (PLSET-OV SURFTYPE points
    // at PLAN-SURFTYPE), then read the whole PLANCOMP record straight from
    // emulator memory. Offsets relative to the SURFTYPE byte (= record+1):
    //   +0 surftype  +1..2 mass  +3 life  +8 min  +11..13 mineral1/2/3
    //   +14 coldest  +15 warmest  +16..17 atmo-activity  +18 atmo-density
    // PLAN-RUL deterministically derives ATMO/HYDRO: it seeds the RNG from the
    // system X,Y (WED8E !XYSEED) then sets them from stored fields (life>0 ->
    // HYDRO=5; Earth-type -> HYDRO=5/ATMO=15; else surftype/atmo-density). This
    // is exactly what the colony EVAL reads, and it's reproducible per planet.
    Feed("0 0 (ORBIT) 1.5!\n");             // deterministic GLOBALSEED for PLAN-RUL
    Feed("PLSET-OV PLAN-RUL\n");
    Feed("PLSET-OV SURFTYPE\n");             // pushes addr of the live record
    if (g_err) {                            // planet broke the emulator
        fprintf(g_csv, "%d,%d,%d,%d,0x%04x,FAILED\n",
                p.x, p.y, p.orbit, p.species, p.seed);
        fflush(g_csv);
        return;
    }
    unsigned a = Read16(regsp + 2); Pop();
    int atmo  = Read16(0x542d);              // ATMO  global (0x542d)
    int hydro = Read16(0x5422);              // HYDRO global (0x5422)
    int surftype = Read8((unsigned short)(a + 0));
    int mass     = Read16((unsigned short)(a + 1));
    int life     = Read8((unsigned short)(a + 3));
    int pmin     = Read8((unsigned short)(a + 8));
    int m1       = Read8((unsigned short)(a + 11));
    int m2       = Read8((unsigned short)(a + 12));
    int m3       = Read8((unsigned short)(a + 13));
    int coldest  = Read8((unsigned short)(a + 14));
    int warmest  = Read8((unsigned short)(a + 15));
    int activity = (short)Read16((unsigned short)(a + 16));
    int density  = Read8((unsigned short)(a + 18));
    fprintf(g_csv, "%d,%d,%d,%d,0x%04x,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
            p.x, p.y, p.orbit, p.species, p.seed,
            surftype, mass, life, pmin, coldest, warmest,
            activity, density, atmo, hydro, m1, m2, m3);
    fflush(g_csv);
}

// Dump every NEBULA instance's map center + radius class. Each nebula is an
// instance record in the loaded STAR image; its screen position lives in the
// INST-X / INST-Y fields (the same +0xd/+0xf that call.cpp reads via
// Read16(0x63ef+0xd/0xf)), and #ID-NEBULA uses @INST-SPECIES as the radius
// selector (species 1..10 -> small dot .. huge blob). We set each nebula as
// the current instance with the game's own `<addr> 1.5B >C+S` idiom, then read
// the record fields straight out of emulator memory. No planet setup, so this
// never touches PLAN-RUL and can't trip the Arth hang.
static void DumpNebulae(const char* path)
{
    FILE* f = fopen(path, "w");
    fprintf(f, "x,y,radius\n");
    int count = 0;
    for (const auto& kv : instances)
    {
        const INSTANCEENTRY& e = kv.second;
        if (e.classType != SF_INSTANCE_NEBULA) continue;
        // Open this nebula as the current instance, then read INST-X/INST-Y out
        // of the opened record buffer at 0x63ef+0xd/0xf -- the exact bytes the
        // shipped map-draw loop reads (call.cpp Read16(0x63ef+0xd/0xf)). The
        // radius selector is the instance species (#ID-NEBULA = @INST-SPECIES),
        // which we already have statically in the instance table.
        ForthPushCurrent((uint32_t)e.instanceoffset);
        int x = (short)Read16(0x63ef + 0xd);
        int y = (short)Read16(0x63ef + 0xf);
        ForthPopCurrent();
        // instance coords are stored at *MAPSCALE (=8) resolution; the game
        // draws them as INST-X @ *MAPSCALE / to get 0..255 map cells.
        fprintf(f, "%d,%d,%d\n", x / 8, y / 8, e.species);
        ++count;
    }
    fflush(f); fclose(f);
    HB("DONE nebulae: %d -> %s", count, path);
}

// Dump every ENCOUNTER instance (class 0x3d = the hyperspace COLLIDE class 61
// that calls >ENCOUNTER): pre-placed alien fleet nests. Coordinates read the
// same INST-X/INST-Y bytes as nebulae; species = race id (1 Elowan, 2
// Gazurtoid, 3 Mechan, 6 Spemin, 7 Thrynn, 8 Veloxi, 9 Uhlek, 10 Veloxi
// drone, 11 Minstrel); MAX#SHIPS and ?HOME-PLANET from the HYPER-OV IFields.
static void DumpEncounters(const char* path)
{
    // The instance table is a tree: .off = first child, .sib/.prev = sibling
    // links. An encounter nested under a PLANET is a race presence AT that
    // planet (homeworld orbits!); under a STARSYSTEM, an in-system fleet;
    // otherwise it's a deep-space nest. Resolve each encounter's parent by
    // walking .prev back to some node that is another instance's first child.
    std::unordered_map<int,int> firstChildOf;   // first-child offset -> parent
    for (const auto& kv : instances)
        if (kv.second.off && instances.count(kv.second.off))
            firstChildOf[kv.second.off] = kv.second.instanceoffset;
    auto parentOf = [&](int node) -> int {
        for (int guard = 0; guard < 100000; ++guard) {
            auto fc = firstChildOf.find(node);
            if (fc != firstChildOf.end()) return fc->second;
            auto it = instances.find(node);
            if (it == instances.end() || it->second.prev == node) return 0;
            node = it->second.prev;
        }
        return 0;
    };

    FILE* f = fopen(path, "w");
    // second pass target: authored RUIN instances (fixed surface sites)
    FILE* fr = fopen("tools/planet_extract/_ruins.csv", "w");
    fprintf(fr, "species,ix,iy,px,py,orbit\n");
    for (const auto& kv : instances)
    {
        const INSTANCEENTRY& e = kv.second;
        if (e.classType != SF_INSTANCE_RUIN) continue;
        ForthPushCurrent((uint32_t)e.instanceoffset);
        int ix = (short)Read16(0x63ef + 0xd);   // fixed SURFACE coords
        int iy = (short)Read16(0x63ef + 0xf);
        ForthPopCurrent();
        int px = -1, py = -1, orbit = 0;
        for (int p = parentOf(e.instanceoffset); p; ) {
            auto it = instances.find(p);
            if (it == instances.end()) break;
            if (it->second.classType == SF_INSTANCE_PLANET) {
                auto pl = planets.find(p);
                if (pl != planets.end()) {
                    px = pl->second.x / 8; py = pl->second.y / 8;
                    orbit = pl->second.orbit;
                }
                break;
            }
            p = parentOf(p);
        }
        fprintf(fr, "%d,%d,%d,%d,%d,%d\n", e.species, ix, iy, px, py, orbit);
    }
    fclose(fr);
    fprintf(f, "x,y,species,maxships,home,parentclass,orbit\n");
    int count = 0;
    for (const auto& kv : instances)
    {
        const INSTANCEENTRY& e = kv.second;
        if (e.classType != SF_INSTANCE_ENCOUNTER) continue;
        ForthPushCurrent((uint32_t)e.instanceoffset);
        int x    = (short)Read16(0x63ef + 0xd);
        int y    = (short)Read16(0x63ef + 0xf);
        int maxs = Read8(0x63ef + 0x13);   // MAX#SHIPS  (HYPER-OV +0x13)
        int home = Read8(0x63ef + 0x0b);   // ?HOME-PLANET (HYPER-OV +0x0b)
        ForthPopCurrent();
        // climb to the nearest PLANET or STARSYSTEM ancestor
        int pclass = 0, orbit = 0;
        for (int p = parentOf(e.instanceoffset); p; p = parentOf(p)) {
            auto it = instances.find(p);
            if (it == instances.end()) break;
            int c = it->second.classType;
            if (c == SF_INSTANCE_PLANET) {
                pclass = c;
                auto pl = planets.find(p);
                if (pl != planets.end()) orbit = pl->second.orbit;
                break;
            }
            if (c == SF_INSTANCE_STARSYSTEM) { pclass = c; break; }
        }
        fprintf(f, "%d,%d,%d,%d,%d,%d,%d\n",
                x / 8, y / 8, e.species, maxs, home, pclass, orbit);
        ++count;
    }
    fflush(f); fclose(f);
    HB("DONE encounters: %d -> %s", count, path);
}

// Cold-boot the FORTH (also used to recover after a planet errors out).
static void Boot()
{
    g_keys_clear();            // drop any unconsumed keys
    g_err = false;
    InitCPU();
    InitEmulator("");          // empty path -> load raw STAR0/STARA/STARB
    EnableInterpreter();       // patch.c: BOOT-HOOK + decrypt dictionary
    DisableInterpreterOutput();// silence "ok"/CR echo
    Continue();                // run cold start until it waits for input
    Feed("CCLR\n");
    Feed("STARTER\n");
    Feed("MOUNTA\nLDFONTS\n");
    Feed("GAME-OV\nMOUNTB\n?EGA ON\nGDE\n");
}

int main(int argc, char** argv)
{
    setvbuf(stdout, NULL, _IONBF, 0);

    // Full-res surface dump: ground truth for validating the JS port of the
    // fractal contour generator. Usage: planet_extract fullres x,y,orbit
    // Writes the raw PLANET_WIDTH x PLANET_HEIGHT height bytes. Needs no
    // emulator boot -- GetFullResPlanetData runs in its own memory scope.
    if (argc > 2 && strcmp(argv[1], "fullres") == 0) {
        int fx, fy, forb;
        if (sscanf(argv[2], "%d,%d,%d", &fx, &fy, &forb) != 3) {
            fprintf(stderr, "fullres: expected x,y,orbit\n"); return 1;
        }
        const PLANETENTRY* found = nullptr;
        for (const auto& kv : planets)
            if (kv.second.x == fx && kv.second.y == fy && kv.second.orbit == forb)
                { found = &kv.second; break; }
        if (!found) { fprintf(stderr, "fullres: planet not found\n"); return 1; }
        FractalGenerator gen;
        if (!gen.Initialize("sf1_planet_surfaces.bin")) return 1;
        auto d = gen.GetFullResPlanetData((uint16_t)found->instanceoffset);
        char path[256];
        sprintf(path, "tools/planet_extract/_fullres_%d_%d_%d.bin", fx, fy, forb);
        FILE* f = fopen(path, "wb");
        fwrite(d.image.data(), 1, d.image.size(), f);
        fclose(f);
        printf("wrote %s (%zu bytes, seed 0x%04x)\n", path, d.image.size(), found->seed);
        return 0;
    }

    HB("booting...");
    Boot();
    HB("BOOT OK");

    // Contour mode: run the LIVE game FORTH's NEWCONTOUR for one planet/site
    // and dump the 61x101 CONTOUR array -- the ultimate ground truth to check
    // fract.cpp / the JS port against. Usage: contour x,y,orbit [XCON [YCON]]
    if (argc > 2 && strcmp(argv[1], "contour") == 0) {
        int fx, fy, forb;
        if (sscanf(argv[2], "%d,%d,%d", &fx, &fy, &forb) != 3) {
            fprintf(stderr, "contour: expected x,y,orbit\n"); return 1;
        }
        int xc = (argc > 3) ? atoi(argv[3]) : 305;   // default: tile (5,4)
        int yc = (argc > 4) ? atoi(argv[4]) : 404;
        const PLANETENTRY* fp = nullptr;
        for (const auto& kv : planets)
            if (kv.second.x==fx && kv.second.y==fy && kv.second.orbit==forb)
                { fp=&kv.second; break; }
        if (!fp) { fprintf(stderr, "contour: planet not found\n"); return 1; }
        SetupPlanet(fp->seed, (unsigned)fp->starsystemoffset,
                    (unsigned)fp->instanceoffset, fp->orbit);
        Feed("FRACT-OV MERCATOR-GEN\n");      // fill the MERCATOR array (game's own)
        HB("MERCATOR-GEN %s", g_err ? "ERR" : "ok");
        Write16(0x5916, (unsigned short)xc);  // XCON
        Write16(0x5921, (unsigned short)yc);  // YCON
        Feed("FRACT-OV NEWCONTOUR\n");
        HB("NEWCONTOUR %s (XCON=%d YCON=%d)", g_err ? "ERR" : "ok", xc, yc);
        // dump CONTOUR via its own row table (seg 0x7cbe, rowTable 0x1811)
        char path[256];
        sprintf(path, "tools/planet_extract/_contour_forth_%d_%d_%d_%d_%d.bin",
                fx, fy, forb, xc, yc);
        FILE* f = fopen(path, "wb");
        for (int y = 0; y < 101; y++) {
            unsigned short ro = Read16Long(0x7cbe, 0x1811 + y*2);
            for (int x = 0; x < 61; x++) fputc(Read8Long(0x7cbe, ro + x), f);
        }
        fclose(f);
        printf("wrote %s (seed 0x%04x, err=%d)\n", path, fp->seed, g_err);
        return 0;
    }

    // Verts mode: dump the ORBIT-OV globe mesh (VERTEX/FACET/FACE arrays) --
    // the game's actual 3D planet tessellation, to derive the true projection.
    if (argc > 1 && strcmp(argv[1], "verts") == 0) {
        // load the mesh records exactly like ORBIT-OV's loaders (WDED4 etc.):
        //   XHBUF-SEG @ DUP <rec> FILE<  0 <array> 6 + @ 0 <len> LCMOVE
        Feed("XHBUF-SEG @ DUP 77 FILE< 0 VERTEX 6 + @ 0 402 LCMOVE\n");
        Feed("XHBUF-SEG @ DUP 76 FILE< 0 FACET 6 + @ 0 288 LCMOVE\n");
        Feed("XHBUF-SEG @ DUP 75 FILE< 0 GPOLY 6 + @ 0 356 LCMOVE\n");
        HB("mesh records loaded (err=%d)", g_err);
        FILE* f = fopen("tools/planet_extract/_globe_mesh.txt", "w");
        // VERTEX: 134 rows x 3 signed bytes (x,y,z), seg 0x9695 rowTable 0x192
        fprintf(f, "VERTEX (134 x int8 x,y,z)\n");
        for (int i = 0; i < 134; i++) {
            unsigned short ro = Read16Long(0x9695, 0x192 + i*2);
            fprintf(f, "%3d: %4d %4d %4d\n", i,
                (signed char)Read8Long(0x9695, ro+0),
                (signed char)Read8Long(0x9695, ro+1),
                (signed char)Read8Long(0x9695, ro+2));
        }
        // FACET: 72 rows x 4 bytes (vertex indices), seg 0x9679 rowTable 0x120
        fprintf(f, "FACET (72 x 4 vertex idx)\n");
        for (int i = 0; i < 72; i++) {
            unsigned short ro = Read16Long(0x9679, 0x120 + i*2);
            fprintf(f, "%3d: %3u %3u %3u %3u\n", i,
                Read8Long(0x9679, ro+0), Read8Long(0x9679, ro+1),
                Read8Long(0x9679, ro+2), Read8Long(0x9679, ro+3));
        }
        // FACE: 72 rows x {u16 offset, u8 count}, seg 0x9662 rowTable 0xd8
        fprintf(f, "FACE (72 x offset,count)\n");
        for (int i = 0; i < 72; i++) {
            unsigned short ro = Read16Long(0x9662, 0xd8 + i*2);
            fprintf(f, "%3d: 0x%04x %3u\n", i,
                Read16Long(0x9662, ro), Read8Long(0x9662, ro+2));
        }
        fclose(f);
        printf("wrote tools/planet_extract/_globe_mesh.txt\n");
        return 0;
    }

    // Encounter mode: dump alien fleet nests (position/race/ships), then exit.
    if (argc > 1 && strcmp(argv[1], "encounters") == 0) {
        DumpEncounters("tools/planet_extract/_encounters.csv");
        return 0;
    }

    // Nebula mode: dump the 70 nebula centers + radius classes, then exit.
    if (argc > 1 && strcmp(argv[1], "neb") == 0) {
        // Probe the WLD>SCR scale globals so we can convert the ?IN-NEB radius
        // (29*species screen px) into map units. WLD>SCR does:
        //   scr = (wld - LLDEST) * PIXden / PIXnum + VIS   [from SCR_to_WLD inv]
        // so px-per-worldunit = PIXden/PIXnum. inst-x is stored *MAPSCALE(8).
        HB("SCALE x: num=0x6213=%d den=0x6211=%d  y: num=0x6223=%d den=0x6221=%d",
           (short)Read16(0x6213), (short)Read16(0x6211),
           (short)Read16(0x6223), (short)Read16(0x6221));
        DumpNebulae("tools/planet_extract/_nebulae.csv");
        return 0;
    }

    g_csv = fopen("tools/planet_extract/_planets.csv", "w");
    fprintf(g_csv, "x,y,orbit,species,seed,surftype,mass,life,min,"
                   "coldest,warmest,activity,density,atmo,hydro,min1,min2,min3\n");
    fflush(g_csv);

    int n = 0, skipped = 0, total = (int)planets.size();
    int limit = (argc > 1) ? atoi(argv[1]) : 0;   // 0 = all
    HB("looping %d planets%s...", total, limit ? " (LIMITED)" : "");
    for (const auto& kv : planets)
    {
        const PLANETENTRY& p = kv.second;
        if (p.x == 125 && p.y == 100) {   // Arth home system: PLAN-RUL hangs here
            fprintf(g_csv, "%d,%d,%d,%d,0x%04x,ARTH\n", p.x, p.y, p.orbit, p.species, p.seed);
            ++n; continue;
        }
        g_err = false;
        SetupPlanet(p.seed, (unsigned)p.starsystemoffset,
                    (unsigned)p.instanceoffset, p.orbit);
        ReadPlanet(p);             // writes a CSV row (or a FAILED row if g_err)
        if (g_err) {               // this planet broke the emulator -> recover
            skipped++;
            HB("  SKIP %d,%d o%d (emu error) -- rebooting", p.x, p.y, p.orbit);
            Boot();                // clean state for the next planet
        }
        ++n;
        if (n % 25 == 0)
            HB("PROGRESS %d/%d planets (%.0f%%, %d skipped)",
               n, total, 100.0 * n / total, skipped);
        if (limit && n >= limit) break;
    }
    fclose(g_csv);
    HB("DONE: %d planets, %d skipped -> _planets.csv", n, skipped);
    return 0;
}

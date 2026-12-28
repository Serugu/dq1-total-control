# Dragon Quest (Famicom, 1986): Total Control

**Found by Celken & Claude Opus 5.6**

[日本語](README.ja.md)

A proof of concept for arbitrary code execution in the Japanese Famicom version of *Dragon Quest*. From power-on, scripted input on controller port 1 and one console reset take over the CPU, load a 630-byte bullet hell game into RAM, and play it.

[![The bullet hell running inside Dragon Quest](docs/bullet-hell.png)](https://www.youtube.com/watch?v=ZQTiNLVKrdM)

**[Watch the video on YouTube](https://www.youtube.com/watch?v=ZQTiNLVKrdM)**

## Thanks

This PoC stands on earlier work by other people. Thank you.

- **cheap** found the [Stone of Sunlight glitch](https://www.nicovideo.jp/watch/sm40160521), the bug everything here starts from.
- **TaoTao** used it in a [TAS of this game (TASVideos #8072)](https://tasvideos.org/8072S), and explained in the submission text that the game ends up reading zero page as text commands. That was our starting point.
- **segaloco** maintains the [dq1disasm](https://gitlab.com/segaloco/dq1disasm) disassembly, which made the analysis possible.

## Contents

- [Replay it](#replay-it)
- [The bug](#the-bug)
- [From stray text to a write into the stack](#from-stray-text-to-a-write-into-the-stack)
- [First pass: clearing the stack](#first-pass-clearing-the-stack)
- [Second pass: hijacking the return address](#second-pass-hijacking-the-return-address)
- [The hero is the loader](#the-hero-is-the-loader)
- [Loading stages](#loading-stages)
- [The bullet hell](#the-bullet-hell)
- [Route](#route)
- [Input format](#input-format)
- [What has and has not been tested](#what-has-and-has-not-been-tested)

## Replay it

The ROM is not included. You need the Japanese version (mapper 3, 32 KB PRG, 32 KB CHR):

| Part | Checksum |
|---|---|
| PRG CRC32 | `84EFD927` |
| CHR CRC32 | `62CE72F9` |
| PRG + CHR SHA-1, no header | `4e72277dc2ab3b70b29086c0664014caf6e16cb2` |

### Watch

1. In Mesen 2.1.1, set port 1 to a standard NES controller and turn on "allow invalid input". The payload needs opposite directions.
2. Open the ROM, then open and run [`movie/play.lua`](movie/play.lua) in the script window. The input data is inside the script.
3. When the script asks, do a **Power Cycle** (Ctrl+T). A Reset is not enough.
4. Leave the controller alone. At normal speed the run takes about 15 minutes, with the takeover at about 13:40. The script reports at the end whether RAM matches.

The scripts only press buttons and Reset once. They never write to game memory.

### Verify

Copy `movie/verify.lua` and the ROM (as `dq1.nes`) next to `Mesen.exe` and run this in PowerShell. It takes one to two minutes. Exit code 0 means all 2 KB of final RAM match, 1 means a desync.

```powershell
$p = Start-Process .\Mesen.exe -Wait -PassThru -ArgumentList '--testrunner','--timeout=300','--nes.autoConfigureInput=false','--nes.port1.type=NesController','--nes.allowInvalidInput=true','--nes.ramPowerOnState=Random','verify.lua','dq1.nes'; $p.ExitCode
```

### Files

| Path | Contents |
|---|---|
| `video/` | Edited video, 3:14, no sound. The playthrough is sped up and paused |
| `movie/play.lua`, `movie/verify.lua` | Self-contained replay scripts |
| `movie/dq1-danmaku.log`, `.rst` | Raw input, and the poll number of the reset |
| `source/tools/` | 6502 payload, assembler, script compiler, dodge planner |
| `source/tas/` | Lua used to search the route. For reading: it needs savestates that are not included |

## The bug

The game remembers opened chests as X, Y pairs in eight slots at `$2A-$39`. Normally they are cleared when you leave a dungeon. Dying does not clear them, so five chests from a cave plus the three in the throne room fill all eight.

When you then take a chest, the game finds no free slot and skips the code that prepares the item name. The message prints a leftover `12345` and hits an end marker in the middle of a line.

After that, two positions disagree. The screen column returns to the left edge, but the RAM write position stays in the middle of the line. The next text runs past the right edge of the window buffer. When the inventory window closes, four `$FE` bytes are left behind in that area. `$FE` is the text engine's newline command.

## From stray text to a write into the stack

Discarding an item scrolls the message window. The game redraws the window by feeding its own RAM buffer back through the text engine, using `$0C/$0D` as the start of the current output row:

- each scrolled row adds `$20`
- each newline (`$FE`) adds `$40`, and copies `$0C/$0D` to the active write pointer `$42/$43`

The four stray newlines add `$100`, which pushes the pointer out of the window buffer. NES RAM repeats every 2 KB, so writes from `$0800` land in zero page. These are the row starts recorded in this run:

| Row start | Real address | What is there |
|---|---|---|
| `$0666` | `$0666` | the message window |
| `$07E6` | `$07E6` | far below the window |
| `$0806` | `$0006` | zero page, including the row pointer itself |

The row that starts at `$0806` reads from `$0826`, 32 bytes ahead. It therefore copies `$2C/$2D` to `$0C/$0D`. Those two source bytes are the **second chest's X and Y**. We open the chest at (10, 9) second, so:

```text
$2C = $0A (X)  ->  $0C      row pointer = $090A
$2D = $09 (Y)  ->  $0D                  = mirror of $010A, the CPU stack
```

The Y coordinate selects the memory page. A chest at Y = 9 (or 1) selects the stack.

The same row later reads `$4F`, the game's frame counter, as if it were text. That gives a one-frame switch between two paths:

| `$4F` when read | Meaning to the text engine | Next row |
|---|---|---|
| `$FE` | newline, add `$40` | `$094A` (used in the first pass) |
| `$FF` | end of row, scrolling adds `$20` | `$092A` (used in the second pass) |

## First pass: clearing the stack

At startup the game clears zero page, but `$0100-$01DB` can keep whatever was in RAM at power-on. The text engine reads through that area, so different power-on values gave different results.

The first pass uses the glitch to remove that problem. A level 1 hero does the whole setup, and the torch is discarded on a frame where the random number high byte `$95` is `$F7`. That is the text engine's run-length command, and the next byte, `$FF`, becomes the count. The runs overwrite the stack page and end as zeros over `$016A-$01E8`. The game hangs.

Then the console is **reset**. Reset does not clear the stack page, so the second pass starts from a known state. Of the 128 bytes at `$0160-$01DF`, 127 are zero at that point. The remaining one is `$6A` at `$0169`, a value the glitch itself writes. Bytes near `$0111-$0149` can still differ, and did not affect the result in the states we tested.

## Second pass: hijacking the return address

A second password starts a level 24 hero, and the setup is repeated. This time the output continues from `$092A` up through the stack, until it reaches the return address of the text routine at `$01E8/$01E9`:

```text
$BD0C  JSR window_putc      pushes $BD0E

write $0B to $01E8          return address $BD0B: returns to $BD0C,
                            which calls again and pushes $BD0E again
write $0B to $01E9          return address $0B0E: returns to $0B0F, in RAM
```

`$0B0F` mirrors `$030F`, the queue of pending screen updates. Its bytes happen to decode to code that leads to zero page. The recorded path is:

```text
$0B0F -> $0BAD ... $0BB4 -> $00AA ... $00B9 -> $00BA
```

`$00BA` is where the hero's stats begin.

## The hero is the loader

![Hero stats read as 6502 code](docs/hero-loader.png)

The stats sit in a row from `$BA` to `$C7`. This hero's stats are a 6502 program that writes one byte per button press:

| Stat | Address | Bytes | Instruction | Effect |
|---|---|---|---|---|
| EXP 45060 | `$BA` | `04 B0` | `NOP $B0` | none |
| Gold 288, equipment `CE` | `$BC` | `20 01 CE` | `JSR $CE01` | wait for release, then for a press. Returns the buttons in A |
| 4 keys, 2 herbs | `$BF` | `04 02` | `NOP $02` | none |
| Items 1-2 | `$C1` | `48` | `PHA` | move the stack pointer down by one |
| Items 3-4 | `$C2` | `BA` | `TSX` | use the stack pointer as the index |
| Items 5-8 | `$C3` | `95 11` | `STA $11,X` | store the byte |
| HP 76, MP 157, level 24 | `$C5` | `4C 9D 18` | `JMP $189D` | mirror of `$009D`, runs forward to `$BA` again |

EXP has to match level 24, so that value is fixed first and has to be harmless. The rest comes from three places:

- **Password:** level, EXP, equipment, items and starting gold. Starting values are 451 gold, 6 keys, 1 herb.
- **Gold:** chests bring it to 576. Dying halves it to 288, which is `$0120`.
- **HP and MP:** the password starts at 170 and 161. Seven damage tiles and one healing spell give exactly 76 and 157.

`PHA` lowers the stack pointer once per loop, so the store address walks **downwards** through zero page, toward the loader itself.

## Loading stages

**Stage 0** is the hero. Each byte is held for two polls and released for three, because `$CE01` waits for a release and then a press. An empty pad only means "wait", so stage 0 cannot send `$00`. It writes stage 1 to `$C8` and finally changes the operand at `$C6/$C7`. That turns the hero's own `JMP $189D` into `JMP $18C8`, which starts stage 1.

**Stage 1** is 21 bytes at `$C8`. It reads one byte per frame, and `$00` works from here on:

```asm
      LDX #$FF
loop: INX
      JSR $AB9B        ; wait for NMI
      JSR $B8C3        ; read the controller
      LDA $47          ; button state as one byte
      STA $0710,X
      CPX #$96
      BNE loop
      JMP $0710
```

**Stage 2** is a 151-byte interpreter at `$0710`. It resets the stack pointer, then runs commands from the controller at one byte per frame:

| Command | Arguments | Action |
|---|---|---|
| `0` | | do nothing for a frame |
| `1` | lo, hi, n, data | write n bytes to RAM |
| `2` | hi, lo, n, data | write n bytes to video memory |
| `3` | lo, hi, A | call a routine with A set |
| `4` | hi, lo, n, value | fill video memory |

Everything on screen after this point is built with those commands. The code and data come from the controller. The tiles, sound effects, music and some routines are the game's own.

## The bullet hell

The game code is 630 bytes at `$0400` ([`source/tools/danmaku.py`](source/tools/danmaku.py)).

- 40 bullets with 8.8 fixed-point position and speed. Speeds come from a 32-step sine table.
- 63 of the 64 hardware sprites are in use: 40 bullets, 22 for the Dragonlord, 1 for the player. Bullet sprites rotate through the sprite table every frame, so when too many share a line they flicker instead of vanishing.
- A hit is a bullet within 3 pixels on both axes. Hits are counted in RAM, and all three rounds end with 0.

| Round | Frames | Pattern |
|---|---|---|
| 1 | 384 | columns from both sides with moving gaps |
| 2 | 448 | two-armed spiral |
| 3 | 512 | 15-bullet rings, with half of the box taken away |

The dodging is planned offline. A Python model does the same integer arithmetic as the 6502 code, so it knows every bullet position in advance. [`dodge.py`](source/tools/dodge.py) works backwards from the last frame to find every position that can still survive. It then searches forwards among those for a path that passes close to bullets.

`python source/tools/scene2.py` rebuilds the payload into `source/out/`.

## Route

| Poll | Event |
|---|---|
| 1 | Power-on, then the first password: `とねばいぬ ひまがいぎざぞ でいねみや ぢすな` |
| 7,303 | Reaches the cave, opens five chests, (10, 9) second |
| 13,960 | Dies on purpose. All eight slots are full |
| 18,608 | Reaches the Stone of Sunlight |
| 19,606 | First pass: stack cleared |
| 19,772 | **Reset** |
| 19,794 | Second password: `ろあゆろる どさのぎはぶぜ でいふおづ そとれ` |
| 31,334 | Back in the cave with 5 HP |
| 42,372 | Second death, gold 576 becomes 288 |
| 46,610 | HP 76, MP 157 |
| 49,297 | **Second pass: takeover** |
| 51,339 | Bullet hell starts |
| 54,259 | End of input |

## Input format

`dq1-danmaku.log` has one byte per controller poll, 54,259 in total. Bits: `80` right, `40` left, `20` down, `10` up, `08` start, `04` select, `02` B, `01` A.

- Values are counted per **poll**, not per video frame. Take care when converting to other movie formats.
- 528 polls contain opposite directions: 358 up+down, 291 left+right, 121 of them both. All come after the takeover, from poll 49,308 on. None are in the three dodging rounds.

## What has and has not been tested

Tested in Mesen 2.1.1 on Windows, both headless and in the normal window:

- Replays from power-on with RAM set to all `00`, all `FF`, and random values end with identical RAM.
- As a control, shifting the input by one poll makes `verify.lua` report a desync.

Not tested or not claimed:

- Real hardware and other emulators.
- Every possible power-on state.
- Every possible payload. This input uses 208 of the 256 byte values.
- Interactive play. The final menu choice is scripted, and there is no game over.

## Rights

Unofficial fan work.

© 1986 ARMOR PROJECT/BIRD STUDIO/SPIKE CHUNSOFT/SQUARE ENIX All Rights Reserved.  
© SUGIYAMA KOBO

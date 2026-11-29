# Atelier Rorona: The Alchemist of Arland 3DS English Patch

This patch is for 3DS version of Atelier Rorona<br> 新・ロロナのアトリエ はじまりの物語 ~アーランドの錬金術士<br> (Shin Rorona no atorie hajimari no monogatari ~ arando no renkinjyutsushi ~)
<br><br>Based on Atelier Rorona Plus PSVita version.
<br>Atelier Astrid extra story is translated by me.

## What's translated or ported
- All event dialogue ported from the Vita version
- All NPC dialogue ported
- Item names, monster names, traits, effects, recipe books, weapon/armor/acc names ported
- 3DS only extra story ~ Atelier Astrid ~ translated
- All UI including menu, synthesis, and battle translated using the original text from the Vita version
- Tutorials translated using the original text from the Vita version

Some menu terms and other text had to be shortened or adjusted to fit the 3DS's smaller UI. Examples:
- Quality → Qual.
- Quantity → Qty.
- Lightning → Ltng.
- Earth → Erth.

## What's not translated or ported
- The game main logo
- All images in the Library/Help (the description itself has been translated)
- Japanese text in the tutorials, except for the text highlighted in pink

#### No English dub option and no planning to add it.

## How to install the patch using xdelta (Recommended)

You can use ROM extractor too, guide in the ZIP.
 #### What you need

1. Your own DECRYPTED dump of the game in .3ds format
   (dump it from your cartridge with GodMode9).
   <br>It must match exactly:
     <br>SHA-1: c2faff1bc948051772aff2efcf6365adfc5d8f76
2. A patching tool: xdelta UI or Delta Patcher,
3. The patch file from this zip: AtelierRorona3DSEngPatch v1.0.1.xdelta


 #### How to patch
 
1. Download xdelta here: https://github.com/jmacd/xdelta-gpl/releases/tag/v3.0.11
2. Put the files in one folder:
   - Patch  file      : AtelierRorona3DSEngPatch v1.0.1.xdelta
   - Xdelta exe file  : xdelta3-3.0.11-i686.exe (Rename it to xdelta3.exe)
   - Original file    : your .3ds dump (Rename it to original.3ds) 
2. Open CMD from your folder and input this line:<br>
``` xdelta3 -d -s original.3ds AtelierRorona3DSEngPatch v1.0.1.xdelta Rorona3DS_EN_v1.0.1.3ds ```
3. Your output files will be : Rorona3DS_EN_v1.0.1.3ds
4. Done!
 
If the patch fails with a checksum or "source" error, your dump is
not identical to the one above. Check its SHA-1 first using this line:<br>
```certutil -hashfile original.3ds SHA1```

### Only works with 0.2.0 version. Don’t update the game if you want to use this patch.

## Disclaimer
This patch is only tested using Azahar emulator on PC and not tested on actual hardware ATM.
Use this patch at your own risk. I'm not responsible for any damage, data loss, or other issues that may occur to your 3DS or any of your device while installing or using this patch.

Please make sure you follow the installation instructions carefully and always keep a backup of your original files.

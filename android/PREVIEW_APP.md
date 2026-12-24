# Treehouse Preview: every drafted screen in one separate app

**Not compiled.** Everything in `android/preview/` was written without the Android build tools, like the drafts it shows. This page says what it is, exactly what Punch runs on the Mac, and what is most likely to need fixing first.

## What it is
A second, separate app called **Treehouse Preview**. It opens to a plain list of every drafted screen. Tapping a line draws that screen with the prototype's made-up data, so Taylor can hold it beside the real app and beside the reference pictures in `design/screens/`.

- **Its own app.** App id `com.taylorwanty.treehouse.preview`, name "Treehouse Preview". It installs next to the real app and never replaces or upgrades it.
- **Made-up data only.** Each screen is the draft's own `@Preview`, which carries the prototype's sample data inside the file. The app reads nothing from the phone.
- **No network permission.** The manifest asks for no permission at all, and removes the network permission if a library tries to add one. There is no code in it that reaches the Mac, Punch, Caesar or any account.
- **None of the real app's code.** It compiles only the draft files named in `android/preview/drafts.txt`, plus four small stand-ins for the app names the drafts lean on (`AgentRoute`, `V83ShellMode`, `CommandCard`, the two buttons and the attachment size limit). The stand-ins are marked "for the preview app only".
- **Signed with the Mac's ordinary debug key**, not Taylor's private signing key. It is for his own Pixel, not for sharing.

## What Punch runs
From a checkout of treehouse-android that already has the drafts copied in (see `HANDOFF_FOR_PUNCH.md`), or a throwaway copy of it:

1. In treehouse-next, refresh the list of previews, in case a draft changed:
   ```
   python3 android/preview/preview_list.py
   ```
2. Copy the folder `android/preview/` from treehouse-next to `preview/` at the top of the treehouse-android copy (next to `app/`).
3. Add one line at the end of that copy's `settings.gradle.kts`:
   ```
   include(":preview")
   ```
4. Build it:
   ```
   ./gradlew :preview:assembleDebug
   ```
5. Install it on the Pixel:
   ```
   adb install -r preview/build/outputs/apk/debug/preview-debug.apk
   ```
6. Check it asks for nothing, before handing the phone over:
   ```
   $ANDROID_HOME/build-tools/37.0.0/aapt2 dump permissions preview/build/outputs/apk/debug/preview-debug.apk
   ```
   The answer should list no `uses-permission` line.

Steps 2 and 3 change the treehouse-android copy on the Mac. Nothing in this repository changes treehouse-android, and whether `:preview` is ever committed there is Punch's and Taylor's call.

## What to expect to fix first
Listed most likely first. None of these was tried.
1. **The drafts themselves.** They have never been compiled, so the first build will most likely stop in a draft file, not in the preview app. Fix the draft in `:app`; the preview app takes the same file.
2. **The line that adds the drafts to the build** (`sourceSets.getByName("main").java.directories.add(...)` in `preview/build.gradle.kts`). It copies the way `app/build.gradle.kts` adds a folder on the Dec 18 branch. If the build says it cannot find `TreehouseTokens` or a draft, this line is why.
3. **Opening a preview by name.** The list starts the Compose tooling's own `PreviewActivity` with the preview's name under the key `composable`, which is how Android Studio runs a preview on a phone. Written from memory of that library, not checked against the version the app uses. If a tap shows a blank screen or closes, this is why; the fallback is to open the same previews in Android Studio's preview pane, which needs nothing from this folder.
4. **The stand-ins.** They were written down from the Dec 18 branch (f22d1c4). If `AgentRoute`, `V83ShellMode`, `CommandCard` or the buttons have changed since, a draft may compile in `:app` and not here, or the other way round. The real app is right.

## What it does not show
- The top bar, the All, Work and Personal switch and the five tabs: those belong to the shell, and a preview draws one screen or one sheet on its own.
- Anything moving between screens. Each line is one still state; buttons inside a preview do nothing.
- Real text sizes if the phone's font size is changed: it follows the phone's setting, as the real app will.

## Keeping the list right
`android/preview/preview_list.py` writes `android/preview/drafts.txt` and `PreviewEntries.kt` from the drafts, so neither is edited by hand. `test_preview_app.py` checks that every line in the list points at a preview that exists; a preview added after the list was last written is simply not listed until the tool runs again (step 1).

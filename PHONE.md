# The Kairu phone app (Phase D, ADR-034)

Kotlin, built on GitHub's machines (`.github/workflows/phone.yml`), installed on the Mivi phone with `adb` over Wi-Fi.
The PC never runs Android Studio: it only needs Google's small platform-tools (`adb`).

Built so far: **D0 (setup)**. The app installs and opens, showing Kairu's logo and "Not paired yet". Each later stage
(D1 pairing and chat, D2 approvals and STOP, D3 PC control, D4 missions and research) adds only the permissions it needs.

## One-time setup

1. **The phone.** Settings → About phone → tap *Build number* 7 times. Then Settings → System → Developer options →
   turn on **Wireless debugging**. The phone and the PC must be on the same Wi-Fi.
2. **The PC.** Download *SDK Platform-Tools for Windows* from Google
   (developer.android.com/tools/releases/platform-tools) and unzip it so that `C:\platform-tools\adb.exe` exists.
3. **Pair adb with the phone (once).** On the phone, in Wireless debugging, tap *Pair device with pairing code*. It shows an
   address and a 6-digit code. On the PC:

   ```
   kairu phone pair 192.168.1.5:37145 123456
   ```

4. **Connect.** The address at the top of the Wireless debugging screen (not the pairing one):

   ```
   kairu phone connect 192.168.1.5:41823
   ```

   This address changes when the phone's Wi-Fi changes or Wireless debugging is turned off and on; connect again then.

## Install or update the app

1. On GitHub: **Actions → Phone app → the newest green run → Artifacts → kairu-phone**. It downloads as a `.zip`.
2. On the PC:

   ```
   kairu phone install
   ```

   It takes the newest `kairu-phone…` file in your Downloads (the `.zip` is fine; give a path to use another one),
   checks that exactly one phone is connected, and installs it. An update keeps the app's data.

`kairu phone status` shows whether adb is found, which phone is connected, and the newest app file.

**The signing key.** Android only updates an app with one signed by the same key. Builds are signed with the owner's key
when the repository has the secrets `KAIRU_PHONE_KEYSTORE` (the keystore, base64) and `KAIRU_PHONE_KEYSTORE_PASSWORD`;
until then GitHub keeps one debug key between builds. If the key ever changes, `kairu phone install` says so: uninstall
Kairu on the phone once (its pairing goes with it), then install again.

`kairu phone` only moves the app to the phone. It is the owner's command, like `kairu voice setup`, never a Kairu action, and
it runs adb with its path and arguments as a list (no shell). It takes the `.apk` out of GitHub's `.zip` by its name only, into
`data/phone/`.

## Gate test D0

1. `kairu phone status`: adb is found and the phone is connected.
2. Download the newest `kairu-phone` artifact from GitHub, then `kairu phone install`: "Kairu is on your phone".
3. On the phone: the Kairu icon (black tile, white ring) is in the app drawer. Open it: the logo, "Kairu", and
   "Not paired yet" with the version number.
4. Install the same build again: it updates in place (no uninstall needed).
5. `py -3.12 tools\check_guardian.py`: every test passes.
